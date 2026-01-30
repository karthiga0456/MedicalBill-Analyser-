import sys
sys.path.append('c:/Users/HP/Desktop/Medical bill analyzer/backend')

from services.ocr import extract_text
from services.bill_parser import parse_bill
from PIL import Image, ImageDraw, ImageFont

# Create a test image with the sample bill content
def create_sample_bill_image():
    # Read the sample bill
    with open('c:/Users/HP/Desktop/Medical bill analyzer/SAMPLE_BILL.txt', 'r', encoding='utf-8') as f:
        bill_text = f.read()

    # Create a white image
    img = Image.new('RGB', (800, 1200), color='white')
    draw = ImageDraw.Draw(img)

    # Try to use a font, fallback to default if not available
    try:
        font = ImageFont.truetype("arial.ttf", 16)
    except:
        font = ImageFont.load_default()

    # Draw the text
    y_position = 50
    for line in bill_text.split('\n'):
        draw.text((50, y_position), line, fill='black', font=font)
        y_position += 25

    # Save the image
    img_path = 'c:/Users/HP/Desktop/Medical bill analyzer/sample_bill_image.png'
    img.save(img_path)
    return img_path

# Test full pipeline
def test_full_pipeline():
    print("Creating sample bill image...")
    img_path = create_sample_bill_image()
    print(f"Sample bill image created: {img_path}")

    print("Extracting text with OCR...")
    extracted_text = extract_text(img_path)

    print(f"Extracted text length: {len(extracted_text)}")
    print("Extracted text:")
    print("-" * 50)
    print(extracted_text[:500] + "..." if len(extracted_text) > 500 else extracted_text)
    print("-" * 50)

    print("Parsing bill...")
    items, total = parse_bill(extracted_text)

    print(f"Parsed items: {len(items)}, Total: {total}")
    if items:
        for item in items:
            print(f"  {item}")
    else:
        print("  No items parsed")

    # Clean up
    import os
    if os.path.exists(img_path):
        os.remove(img_path)
        print("Sample bill image cleaned up")

if __name__ == "__main__":
    test_full_pipeline()