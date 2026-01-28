#!/usr/bin/env python
"""
Medical Bill Analyzer - Diagnostic Tool
Run this to identify exactly what's not working
"""

import sys
import os

def check_python():
    """Check Python version"""
    version = sys.version_info
    print(f"\n[1] Python Check")
    print(f"    Version: {version.major}.{version.minor}.{version.micro}")
    if version.major >= 3 and version.minor >= 10:
        print("    ✓ PASS - Python 3.10+ detected")
        return True
    else:
        print("    ✗ FAIL - Need Python 3.10 or higher")
        return False

def check_packages():
    """Check if all required packages are installed"""
    print(f"\n[2] Python Packages Check")
    
    packages = {
        'fastapi': 'FastAPI web framework',
        'uvicorn': 'ASGI server',
        'pytesseract': 'Tesseract OCR wrapper',
        'PIL': 'Image processing',
        'spacy': 'NLP library',
    }
    
    all_ok = True
    for pkg, desc in packages.items():
        try:
            __import__(pkg)
            print(f"    ✓ {pkg:15} - {desc}")
        except ImportError:
            print(f"    ✗ {pkg:15} - MISSING! Install with: pip install {pkg}")
            all_ok = False
    
    return all_ok

def check_spacy_model():
    """Check if spaCy model is downloaded"""
    print(f"\n[3] spaCy NLP Model Check")
    
    try:
        import spacy
        try:
            nlp = spacy.load('en_core_web_sm')
            print(f"    ✓ spaCy model loaded successfully")
            print(f"      Pipeline: {nlp.pipe_names}")
            return True
        except OSError:
            print(f"    ✗ spaCy model NOT found")
            print(f"      Install with: python -m spacy download en_core_web_sm")
            return False
    except ImportError:
        print(f"    ✗ spaCy not installed")
        return False

def check_tesseract():
    """Check if Tesseract is installed"""
    print(f"\n[4] Tesseract OCR Check")
    
    try:
        import pytesseract
        try:
            version = pytesseract.get_tesseract_version()
            print(f"    ✓ Tesseract found")
            print(f"      Version: {version.decode().strip() if isinstance(version, bytes) else version}")
            return True
        except pytesseract.TesseractNotFoundError:
            print(f"    ✗ Tesseract NOT installed")
            print(f"      Download from: https://github.com/UB-Mannheim/tesseract/wiki")
            print(f"      Or use: choco install tesseract")
            return False
    except ImportError:
        print(f"    ✗ pytesseract not installed")
        return False

def check_services():
    """Check if backend services can be imported"""
    print(f"\n[5] Backend Services Check")
    
    services = [
        ('services.ocr', 'OCR Service'),
        ('services.bill_parser', 'Bill Parser'),
        ('services.ai_bill_classifier', 'AI Classifier'),
        ('services.insurance_rules', 'Insurance Rules'),
    ]
    
    all_ok = True
    for module, name in services:
        try:
            __import__(module)
            print(f"    ✓ {name:20} - OK")
        except ImportError as e:
            print(f"    ✗ {name:20} - ERROR: {str(e)[:60]}")
            all_ok = False
        except Exception as e:
            print(f"    ✗ {name:20} - ERROR: {str(e)[:60]}")
            all_ok = False
    
    return all_ok

def test_ocr():
    """Test OCR with sample image if available"""
    print(f"\n[6] OCR Functionality Test")
    
    try:
        from services.ocr import extract_text
        
        # Test with a simple PNG creation
        try:
            from PIL import Image, ImageDraw
            import tempfile
            
            # Create test image with text
            img = Image.new('RGB', (200, 100), color='white')
            draw = ImageDraw.Draw(img)
            draw.text((10, 10), "Test 5000", fill='black')
            
            # Save to temp file
            with tempfile.NamedTemporaryFile(suffix='.png', delete=False) as f:
                img.save(f.name)
                temp_path = f.name
            
            # Test extraction
            text = extract_text(temp_path)
            os.unlink(temp_path)
            
            if text and '5000' in text:
                print(f"    ✓ OCR working - extracted text successfully")
                return True
            else:
                print(f"    ✗ OCR didn't extract numbers properly")
                print(f"      Extracted: '{text[:100]}'")
                return False
                
        except Exception as e:
            print(f"    ✗ OCR test error: {str(e)[:80]}")
            return False
            
    except ImportError:
        print(f"    ✗ Cannot import OCR service")
        return False

def test_classification():
    """Test NLP classification"""
    print(f"\n[7] NLP Classification Test")
    
    try:
        from services.ai_bill_classifier import classify_line
        
        tests = [
            ('Doctor consultation 5000', 'doctor'),
            ('Room rent ICU 10000', 'room'),
            ('Medicine injection 2000', 'medicine'),
            ('X-ray scan 1500', 'lab'),
        ]
        
        all_ok = True
        for line, expected in tests:
            result = classify_line(line)
            status = "✓" if result == expected else "✗"
            print(f"    {status} '{line[:30]:30}' → {result}")
            if result != expected:
                all_ok = False
        
        return all_ok
        
    except Exception as e:
        print(f"    ✗ Classification error: {str(e)[:80]}")
        return False

def test_parsing():
    """Test bill parsing"""
    print(f"\n[8] Bill Parsing Test")
    
    try:
        from services.bill_parser import parse_bill
        
        sample_bill = """
        Doctor consultation 5000
        Room rent 10000
        Medicine 2000
        X-ray test 1500
        """
        
        items, total = parse_bill(sample_bill)
        
        if len(items) > 0 and total > 0:
            print(f"    ✓ Parsing working")
            print(f"      Items found: {len(items)}")
            print(f"      Total amount: {total}")
            return True
        else:
            print(f"    ✗ Parsing returned no items")
            print(f"      Items: {len(items)}, Total: {total}")
            return False
            
    except Exception as e:
        print(f"    ✗ Parsing error: {str(e)[:80]}")
        return False

def test_rules():
    """Test insurance rules"""
    print(f"\n[9] Insurance Rules Test")
    
    try:
        from services.insurance_rules import apply_rules
        
        items = [
            {'description': 'Doctor', 'category': 'doctor', 'amount': 5000},
            {'description': 'Room', 'category': 'room', 'amount': 10000},
        ]
        
        covered, non_covered, errors = apply_rules(items, 'star-health')
        
        if covered > 0 or non_covered > 0:
            print(f"    ✓ Rules working")
            print(f"      Covered: {covered}, Non-covered: {non_covered}")
            return True
        else:
            print(f"    ✗ Rules returned no coverage")
            return False
            
    except Exception as e:
        print(f"    ✗ Rules error: {str(e)[:80]}")
        return False

def main():
    print("="*60)
    print("Medical Bill Analyzer - Diagnostic Tool")
    print("="*60)
    
    # Change to backend directory
    if os.path.exists('backend'):
        os.chdir('backend')
    
    results = {
        "Python": check_python(),
        "Packages": check_packages(),
        "spaCy Model": check_spacy_model(),
        "Tesseract": check_tesseract(),
        "Services": check_services(),
    }
    
    # Only run functional tests if services passed
    if results.get("Services"):
        results["OCR"] = test_ocr()
        results["Classification"] = test_classification()
        results["Parsing"] = test_parsing()
        results["Rules"] = test_rules()
    
    # Summary
    print("\n" + "="*60)
    print("SUMMARY")
    print("="*60)
    
    passed = sum(1 for v in results.values() if v)
    total = len(results)
    
    for check, status in results.items():
        symbol = "✓" if status else "✗"
        print(f"{symbol} {check}")
    
    print(f"\nPassed: {passed}/{total}")
    
    if passed == total:
        print("\n🎉 All systems ready! Analysis should work now.")
        print("\nNext steps:")
        print("1. Start backend: uvicorn main:app --reload")
        print("2. Start frontend: cd frontend && npm run dev")
        print("3. Open http://localhost:3000")
    else:
        print(f"\n⚠️  {total - passed} issues found. See above for details.")
        print("\nMost common fixes:")
        if not results.get("spaCy Model"):
            print("• Run: python -m spacy download en_core_web_sm")
        if not results.get("Tesseract"):
            print("• Install Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki")
        if not results.get("Packages"):
            print("• Run: pip install -r requirements.txt")
    
    print("="*60 + "\n")

if __name__ == "__main__":
    main()
