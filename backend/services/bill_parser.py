from services.ai_bill_classifier import classify_line
import re
from typing import List, Tuple, Dict, Any

def _extract_amount(line: str) -> float | None:
    """Extract ONLY Rs. formatted amounts. Ignores all other numbers."""
    # STRICT: Only match "Rs. XXXX" or "Rs.XXXX" patterns
    rs_match = re.search(r"Rs\.?\s*([\d,]+\.?\d*)", line)
    if rs_match:
        try:
            num_str = rs_match.group(1).replace(",", "")
            amount = float(num_str)
            return amount if amount > 0 else None
        except (ValueError, AttributeError):
            return None
    return None


def _is_valid_charge_line(line: str) -> bool:
    """A valid charge line MUST have Rs. in it (currency indicator)."""
    # Only process lines with Rs. - everything else is metadata/header
    if "Rs." not in line and "rs." not in line:
        return False
    
    # Skip lines that are only headers/sections
    if line.endswith(":") and len(line) < 50:
        return False
    
    # Skip subtotal/total lines (we'll calculate our own total)
    if re.search(r"(Subtotal|SUBTOTAL|GRAND TOTAL|Grand Total|^Total\s|^TOTAL\s)", line, re.IGNORECASE):
        return False
    
    return True


def parse_bill(text: str) -> Tuple[List[Dict[str, Any]], float]:
    """
    Parse bill with STRICT filtering - only process lines with Rs. currency indicator.
    This avoids all metadata, patient info, and header confusion.
    
    Returns: (items list, total amount)
    """
    items: List[Dict[str, Any]] = []
    total = 0.0

    if not text:
        return items, total

    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]

    for line in lines:
        # STRICT: Only process lines with "Rs." in them
        if not _is_valid_charge_line(line):
            continue
        
        amount = _extract_amount(line)
        
        # Skip lines without valid amounts
        if amount is None:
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

    return items, total
