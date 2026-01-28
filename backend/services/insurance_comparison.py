"""
Insurance comparison service - compares current plan with better alternatives
and calculates potential savings.
"""
import logging
from typing import List, Dict, Any, Tuple

logger = logging.getLogger(__name__)

# Insurance plans database with coverage limits and terms
INSURANCE_PLANS = {
    "no-insurance": {
        "name": "No Insurance",
        "provider": "N/A",
        "room_limit": 0,
        "medicine_coverage": False,
        "annual_limit": 0,
        "co_payment": 100,
        "premium": 0,
    },
    "star-health": {
        "name": "Star Health Insurance",
        "provider": "Star Health",
        "room_limit": 5000,
        "medicine_coverage": True,
        "annual_limit": 500000,
        "co_payment": 10,
        "premium": 12000,
        "deductible": 10000,
    },
    "hdfc-ergo": {
        "name": "HDFC ERGO Health Insurance",
        "provider": "HDFC ERGO",
        "room_limit": 6000,
        "medicine_coverage": True,
        "annual_limit": 750000,
        "co_payment": 15,
        "premium": 15000,
        "deductible": 5000,
    },
    "icici-lombard": {
        "name": "ICICI Lombard Health Insurance",
        "provider": "ICICI Lombard",
        "room_limit": 5500,
        "medicine_coverage": True,
        "annual_limit": 600000,
        "co_payment": 12,
        "premium": 13500,
        "deductible": 7500,
    },
    "ayushman-bharat": {
        "name": "Government – Ayushman Bharat",
        "provider": "Government of India",
        "room_limit": 8000,
        "medicine_coverage": True,
        "annual_limit": 500000,
        "co_payment": 0,
        "premium": 0,
        "deductible": 0,
    },
    "employer-provided": {
        "name": "Employer Provided Health Insurance",
        "provider": "Your Employer",
        "room_limit": 7000,
        "medicine_coverage": True,
        "annual_limit": 1000000,
        "co_payment": 5,
        "premium": 0,
        "deductible": 0,
    },
}


def calculate_coverage_with_plan(
    items: List[Dict[str, Any]], 
    plan_id: str
) -> Tuple[float, float, List[str]]:
    """
    Calculate coverage and non-covered amount for a specific insurance plan.
    Returns (covered_amount, non_covered_amount, errors)
    """
    plan = INSURANCE_PLANS.get(plan_id)
    if not plan:
        return 0, 0, [f"Unknown insurance plan: {plan_id}"]

    covered = 0
    non_covered = 0
    errors = []
    
    room_rent_used = 0
    room_rent_limit = plan.get("room_limit", 0)

    for item in items:
        amount = item.get("amount")
        if amount is None:
            errors.append(f"Missing amount: {item.get('description', 'unknown')}")
            continue

        try:
            amount_val = float(amount)
        except (ValueError, TypeError):
            errors.append(f"Invalid amount: {item.get('description', 'unknown')}")
            continue

        category = item.get("category", "other")

        # Room rent with daily limit
        if category == "room":
            available_room_limit = room_rent_limit - room_rent_used
            if amount_val <= available_room_limit:
                covered += amount_val
                room_rent_used += amount_val
            else:
                covered_portion = available_room_limit if available_room_limit > 0 else 0
                covered += covered_portion
                non_covered += amount_val - covered_portion
                if room_rent_limit > 0:
                    errors.append(f"Room rent exceeds daily limit of ₹{room_rent_limit}")

        # Medicines - check if covered by plan
        elif category == "medicine":
            if plan.get("medicine_coverage", False):
                covered += amount_val
            else:
                non_covered += amount_val
                errors.append("Medicines not covered under this plan")

        # Doctor, lab, procedure - usually fully covered
        elif category in ["doctor", "lab", "procedure", "diagnostic"]:
            covered += amount_val

        # Implants - partial coverage typically
        elif category == "implant":
            covered_percentage = 0.5  # 50% coverage for implants
            covered += amount_val * covered_percentage
            non_covered += amount_val * (1 - covered_percentage)
            errors.append("Implants partially covered (50%)")

        else:
            non_covered += amount_val
            errors.append(f"Uncovered charge: {category}")

    return covered, non_covered, errors


def find_best_alternatives(
    items: List[Dict[str, Any]],
    current_plan_id: str
) -> List[Dict[str, Any]]:
    """
    Compare current plan with all alternatives and find better options.
    Returns list of alternative plans with savings details.
    """
    current_plan = INSURANCE_PLANS.get(current_plan_id)
    if not current_plan:
        return []

    # Calculate current coverage
    current_covered, current_non_covered, _ = calculate_coverage_with_plan(items, current_plan_id)
    current_savings = current_covered
    current_you_pay = current_non_covered
    current_cost = current_plan.get("premium", 0)

    alternatives = []

    for plan_id, plan_info in INSURANCE_PLANS.items():
        if plan_id == current_plan_id or plan_id == "no-insurance":
            continue

        alt_covered, alt_non_covered, alt_errors = calculate_coverage_with_plan(items, plan_id)
        alt_cost = plan_info.get("premium", 0)
        
        # Calculate annual savings (assuming similar bills 4x per year)
        annual_savings = (alt_covered - current_covered) * 4 - (alt_cost - current_cost)
        
        if annual_savings > 0 or alt_covered > current_covered:
            alternatives.append({
                "plan_id": plan_id,
                "plan_name": plan_info.get("name"),
                "provider": plan_info.get("provider"),
                "your_out_of_pocket": alt_non_covered,
                "coverage_improvement": alt_covered - current_covered,
                "annual_premium": alt_cost,
                "estimated_annual_savings": max(0, annual_savings),
                "benefit_summary": f"Save ₹{alt_non_covered - current_you_pay:.0f} on this bill with better room coverage and medicine support",
                "recommendation": "Highly Recommended" if annual_savings > 50000 else "Recommended" if annual_savings > 0 else "Consider"
            })

    # Sort by estimated annual savings (highest first)
    alternatives.sort(key=lambda x: x["estimated_annual_savings"], reverse=True)

    return alternatives[:5]  # Return top 5 alternatives


def get_savings_breakdown(
    items: List[Dict[str, Any]],
    current_plan_id: str,
    alternative_plan_id: str
) -> Dict[str, Any]:
    """
    Get detailed breakdown of how much user saves by switching plans.
    """
    current_covered, current_non_covered, _ = calculate_coverage_with_plan(items, current_plan_id)
    alt_covered, alt_non_covered, _ = calculate_coverage_with_plan(items, alternative_plan_id)
    
    current_plan = INSURANCE_PLANS.get(current_plan_id, {})
    alt_plan = INSURANCE_PLANS.get(alternative_plan_id, {})

    breakdown = {
        "current_plan": {
            "name": current_plan.get("name"),
            "coverage": current_covered,
            "your_pay": current_non_covered,
            "annual_premium": current_plan.get("premium", 0),
        },
        "alternative_plan": {
            "name": alt_plan.get("name"),
            "coverage": alt_covered,
            "your_pay": alt_non_covered,
            "annual_premium": alt_plan.get("premium", 0),
        },
        "savings_on_this_bill": {
            "amount": alt_non_covered - current_non_covered,  # Negative means savings
            "coverage_improvement": alt_covered - current_covered,
        },
        "estimated_annual_savings": (alt_covered - current_covered) * 4 - (alt_plan.get("premium", 0) - current_plan.get("premium", 0))
    }

    return breakdown
