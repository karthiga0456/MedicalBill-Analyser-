def apply_rules(items, plan):
    """
    Apply insurance plan rules to bill items.
    Uses actual plan-specific coverage rules from insurance_comparison.py
    """
    from services.insurance_comparison import INSURANCE_PLANS

    covered = 0.0
    non_covered = 0.0
    errors = []

    # Get plan details
    if plan not in INSURANCE_PLANS:
        # Unknown plan - don't cover anything
        for item in items:
            amt = item.get("amount", 0)
            if amt:
                non_covered += float(amt)
        return covered, non_covered, errors

    plan_info = INSURANCE_PLANS[plan]
    room_limit = plan_info.get("room_limit", 2000)
    medicine_coverage_pct = 100 if plan_info.get("medicine_coverage", False) else 0
    doctor_coverage_pct = plan_info.get("doctor_coverage", 100)
    lab_coverage_pct = plan_info.get("lab_coverage", 80)
    diagnostic_coverage_pct = plan_info.get("diagnostic_coverage", 80)

    for item in items:
        amt = item.get("amount")
        if amt is None:
            errors.append(f"Missing amount for item: {item.get('description', 'unknown')}")
            continue

        try:
            amt_val = float(amt)
        except Exception:
            errors.append(f"Invalid amount for item: {item.get('description', 'unknown')}")
            continue

        category = item.get("category", "other")

        if category == "room":
            # Apply room rent limit
            if amt_val > room_limit:
                covered += room_limit
                non_covered += amt_val - room_limit
            else:
                covered += amt_val

        elif category == "medicine":
            # Apply medicine coverage percentage
            covered_amt = (amt_val * medicine_coverage_pct) / 100
            covered += covered_amt
            non_covered += amt_val - covered_amt

        elif category == "doctor":
            # Doctor visits usually 100% covered
            covered_amt = (amt_val * doctor_coverage_pct) / 100
            covered += covered_amt
            non_covered += amt_val - covered_amt

        elif category == "lab":
            # Lab tests usually 80% covered
            covered_amt = (amt_val * lab_coverage_pct) / 100
            covered += covered_amt
            non_covered += amt_val - covered_amt

        elif category == "diagnostic":
            # Diagnostic procedures usually 80% covered
            covered_amt = (amt_val * diagnostic_coverage_pct) / 100
            covered += covered_amt
            non_covered += amt_val - covered_amt

        elif category in ["procedure", "implant"]:
            # Major procedures - usually high coverage
            covered += amt_val

        else:
            # Unknown category - not covered
            non_covered += amt_val

    return covered, non_covered, errors
