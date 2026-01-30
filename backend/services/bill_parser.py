from services.ai_bill_classifier import classify_line
import re
from typing import List, Tuple, Dict, Any
import os
import json
import logging

logger = logging.getLogger(__name__)

# Load OpenAI API key from environment
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# Lazy import for OpenAI
_openai = None

def _get_openai():
    """Lazy import of OpenAI to avoid startup issues."""
    global _openai
    if _openai is None:
        try:
            import openai
            _openai = openai
        except ImportError:
            _openai = None
    return _openai

def _extract_amount(line: str) -> float | None:
    """Extract amounts in various formats: Rs., INR, or plain numbers that look like currency."""
    # Match Rs. XXXX or Rs.XXXX - find ALL matches and take the last one
    rs_matches = re.findall(r"Rs\.?\s*([\d,]+\.?\d*)", line, re.IGNORECASE)
    if rs_matches:
        try:
            # Take the last amount found (usually the total for the line)
            num_str = rs_matches[-1].replace(",", "")
            amount = float(num_str)
            return amount if amount > 0 else None
        except (ValueError, AttributeError):
            return None
    
    # Match INR XXXX - find ALL matches and take the last one
    inr_matches = re.findall(r"INR\s*([\d,]+\.?\d*)", line, re.IGNORECASE)
    if inr_matches:
        try:
            num_str = inr_matches[-1].replace(",", "")
            amount = float(num_str)
            return amount if amount > 0 else None
        except (ValueError, AttributeError):
            return None
    
    # Match plain amounts (numbers with optional commas/decimals, likely > 10 and < 1000000)
    plain_matches = re.findall(r"([\d,]+\.?\d{0,2})", line)
    if plain_matches:
        try:
            # Take the last plain amount found
            num_str = plain_matches[-1].replace(",", "")
            amount = float(num_str)
            # Heuristic: likely amounts are between 10 and 1,000,000
            if 10 <= amount <= 1000000:
                return amount
        except (ValueError, AttributeError):
            return None
    
    return None


def _is_valid_charge_line(line: str) -> bool:
    """A valid charge line should have an amount and not be headers/totals."""
    if not line or len(line.strip()) < 5:
        return False
    
    # Skip lines that are only headers/sections (end with : and short)
    if line.strip().endswith(":") and len(line.strip()) < 50:
        return False
    
    # Skip subtotal/total lines
    if re.search(r"\b(Subtotal|SUBTOTAL|GRAND TOTAL|Grand Total|^Total\s|^TOTAL\s|Total:|TOTAL:)\b", line, re.IGNORECASE):
        return False
    
    # Skip patient info, dates, doctors, etc.
    if re.search(r"\b(Patient|Date|Doctor|ID|Registration|Invoice|Bill)\b", line, re.IGNORECASE):
        return False
    
    # Skip insurance-related lines
    if re.search(r"\b(Insurance|Coverage|Covered|Pays|Deductible|Provider|Policy)\b", line, re.IGNORECASE):
        return False
    
    # Skip breakdown lines starting with -
    if line.strip().startswith("-"):
        return False
    
    # Skip lines that look like totals (short lines with amounts)
    if len(line.strip()) < 40 and _extract_amount(line):
        # Check for total indicators
        line_lower = line.lower()
        if any(word in line_lower for word in ['total', 'subtotal', 'grand total', 'amount due', 'balance']):
            return False
    
    return True


def _is_total_line(description: str) -> bool:
    """Check if a description indicates a total/subtotal line that should be excluded."""
    description_lower = description.lower()
    
    # Check for common total indicators
    total_indicators = [
        'total', 'subtotal', 'grand total', 'final total', 'amount due', 
        'balance due', 'net amount', 'gross total', 'sum total',
        'total charges', 'total amount', 'total cost', 'total bill',
        'bill total', 'payment total'
    ]
    
    for indicator in total_indicators:
        if indicator in description_lower:
            return True
    
    # Check if description is very short and contains numbers (likely just a total)
    if len(description.strip()) < 30 and re.search(r'\d', description):
        return True
    
    return False


def parse_bill_with_ai(text: str) -> Tuple[List[Dict[str, Any]], float]:
    """Parse bill using OpenAI for better accuracy."""
    if not text or not text.strip():
        return [], 0.0
    
    if not OPENAI_API_KEY:
        logger.warning("OpenAI API key not found, falling back to rule-based parsing")
        return parse_bill_rule_based(text)
    
    try:
        openai = _get_openai()
        if not openai:
            raise ImportError("OpenAI not available")
            
        prompt = f"""Extract all individual medical bill charge items from the following bill text. 
        CRITICAL: Only extract SPECIFIC INDIVIDUAL CHARGES. NEVER include any totals, subtotals, grand totals, or summary amounts.
        
        Look for lines that represent specific charges with amounts. EXCLUDE:
        - Headers and section titles (like "ACCOMMODATION CHARGES:")
        - Patient information, dates, doctor names, hospital info
        - ANY line containing words like: total, subtotal, grand total, amount due, balance, final, sum, net, gross
        - Summary amounts, bill totals, or final calculations
        - Lines that are just numbers or very short descriptions
        
        Examples of what to INCLUDE:
        - "Room Rent - General Ward (5 days @ Rs. 2,500/day) Rs. 12,500.00"
        - "Cardiologist Consultation (2 visits @ Rs. 1,500 each) Rs. 3,000.00"
        - "Antibiotics - Cefixime 200mg (10 tablets) Rs. 850.00"
        
        Examples of what to EXCLUDE:
        - "Total Charges Rs. 36,270.00"
        - "Subtotal Accommodation: Rs. 15,000.00"
        - "Grand Total: Rs. 50,000.00"
        
        For each VALID charge item, provide:
        - description: the full description of the specific charge
        - category: one of [room, doctor, medicine, lab, procedure, diagnostic, implant, therapy, supplies, other]
        - amount: the monetary amount as a number
        
        Be thorough but accurate. Only include actual individual billable items with amounts.
        
        Text:
        {text}
        
        Respond with JSON array: [{{"description": "string", "category": "string", "amount": number}}, ...]"""
        
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=1500,
            temperature=0.1,
        )
        
        result_text = response.choices[0].message.content.strip()
        items = json.loads(result_text)
        
        # Validate and calculate total
        valid_items = []
        total = 0.0
        for item in items:
            if isinstance(item, dict) and 'description' in item and 'category' in item and 'amount' in item:
                try:
                    amount = float(item['amount'])
                    description = item['description'].strip()
                    
                    # Skip total/subtotal lines
                    if _is_total_line(description):
                        logger.info(f"Skipping total line: {description}")
                        continue
                    
                    if amount > 0:
                        valid_items.append({
                            "description": description,
                            "category": item['category'],
                            "amount": amount
                        })
                        total += amount
                except (ValueError, TypeError):
                    continue
        
        # Final validation: ensure total matches sum of items
        calculated_total = sum(item['amount'] for item in valid_items)
        if abs(total - calculated_total) > 0.01:  # Allow for small floating point differences
            logger.warning(f"Total mismatch! AI reported: {total}, calculated: {calculated_total}. Using calculated total.")
            total = calculated_total
        
        logger.info(f"AI parsing successful: {len(valid_items)} items, total: {total}")
        return valid_items, total
        
    except Exception as e:
        logger.warning(f"AI parsing failed: {e}. Using rule-based fallback.")
        return parse_bill_rule_based(text)


def parse_bill_rule_based(text: str) -> Tuple[List[Dict[str, Any]], float]:
    """Fallback rule-based parsing."""
    items: List[Dict[str, Any]] = []
    total = 0.0

    if not text:
        return items, total

    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]

    for line in lines:
        if not _is_valid_charge_line(line):
            continue
        
        amount = _extract_amount(line)
        if amount is None:
            continue
        
        # Additional check: skip total lines
        if _is_total_line(line):
            logger.info(f"Skipping total line in rule-based parsing: {line}")
            continue
        
        # Classify the charge category
        category = classify_line(line)

        item = {
            "description": line,
            "category": category,
            "amount": amount,
        }
        items.append(item)
        total += amount

    # Final validation: ensure total matches sum of items
    calculated_total = sum(item['amount'] for item in items)
    if abs(total - calculated_total) > 0.01:  # Allow for small floating point differences
        logger.warning(f"Total mismatch in rule-based parsing! Reported: {total}, calculated: {calculated_total}. Using calculated total.")
        total = calculated_total
    
    logger.info(f"Rule-based parsing completed: {len(items)} items, total: {total}")
    return items, total


def parse_bill(text: str) -> Tuple[List[Dict[str, Any]], float]:
    """
    Parse bill using AI for better accuracy, with rule-based fallback.
    """
    return parse_bill_with_ai(text)
