import sys
sys.path.append('c:/Users/HP/Desktop/Medical bill analyzer/backend')
from services.bill_parser import parse_bill

with open('c:/Users/HP/Desktop/Medical bill analyzer/SAMPLE_BILL.txt', 'r', encoding='utf-8') as f:
    bill_text = f.read()

print(f'Text length: {len(bill_text)}')

items, total = parse_bill(bill_text)
print(f'Items: {len(items)}, Total: {total}')
if items:
    for item in items:
        print(item)
else:
    print('No items parsed')