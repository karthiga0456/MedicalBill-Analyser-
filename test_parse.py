import sys
sys.path.append('c:/Users/HP/Desktop/Medical bill analyzer/backend')
from services.bill_parser import _is_valid_charge_line, _extract_amount, _is_total_line

# Read sample bill
with open('c:/Users/HP/Desktop/Medical bill analyzer/SAMPLE_BILL.txt', 'r') as f:
    bill_text = f.read()

lines = [ln.strip() for ln in bill_text.splitlines() if ln.strip()]
print(f"Total lines: {len(lines)}")

for line in lines:
    amount = _extract_amount(line)
    if amount:
        is_valid = _is_valid_charge_line(line)
        is_total = _is_total_line(line)
        print(f"Line: '{line}' | Amount: {amount} | Valid: {is_valid} | IsTotal: {is_total}")
    elif len(line) > 10:  # Only print longer lines without amounts
        print(f"Line: '{line}' | No amount")