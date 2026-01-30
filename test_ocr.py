import sys
import os
sys.path.append('c:/Users/HP/Desktop/Medical bill analyzer/backend')

from services.ocr import extract_text
from PIL import Image, ImageDraw, ImageFont

# Create a simple test image with text
def create_test_image():
    # Create a white image
    img = Image.new('RGB', (800, 600), color='white')
    draw = ImageDraw.Draw(img)

    # Try to use a font, fallback to default if not available
    try:
        font = ImageFont.truetype("arial.ttf", 20)
    except:
        font = ImageFont.load_default()

    # Add some test text
    test_text = """Medical Bill Test
Hospital: City General Hospital
Patient: John Doe
Date: 2024-01-15

Services:
Consultation: ₹500
X-Ray: ₹1200
Blood Test: ₹800

Total: ₹2500"""

    # Draw the text
    y_position = 50
    for line in test_text.split('\n'):
        draw.text((50, y_position), line, fill='black', font=font)
        y_position += 30

    # Save the image
    img_path = 'c:/Users/HP/Desktop/Medical bill analyzer/test_bill.png'
    img.save(img_path)
    return img_path

# Test OCR
def test_ocr():
    print("Creating test image...")
    img_path = create_test_image()
    print(f"Test image created: {img_path}")

    print("Testing OCR...")
    extracted_text = extract_text(img_path)

    print(f"Extracted text length: {len(extracted_text)}")
    print("Extracted text:")
    print("-" * 50)
    print(extracted_text)
    print("-" * 50)

    # Clean up
    if os.path.exists(img_path):
        os.remove(img_path)
        print("Test image cleaned up")

if __name__ == "__main__":
    test_ocr()