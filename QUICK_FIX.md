# Analysis Not Working - Diagnosis & Fix

## Root Cause Analysis

Your analysis may not be working due to **missing system dependencies**. Here's what was found and fixed:

### Issues Identified:

1. ✅ **spaCy NLP was missing from requirements.txt**
   - **Impact**: AI classification couldn't run, no items would be extracted
   - **Fixed**: Added `spacy==3.7.2` to requirements.txt

2. ✅ **Tesseract OCR detection was basic**
   - **Impact**: Better error handling needed for Windows paths
   - **Fixed**: Enhanced `ocr.py` to auto-detect common Tesseract paths

3. ✅ **No installation automation**
   - **Impact**: Manual setup prone to errors
   - **Fixed**: Created `setup.bat` for Windows automatic setup

## Quick Fix Checklist

### Step 1: Install spaCy (MOST IMPORTANT)
```bash
cd backend
pip install spacy==3.7.2
python -m spacy download en_core_web_sm
```

### Step 2: Install/Verify Tesseract
```bash
# Check if installed
tesseract --version

# If not found, install from:
# https://github.com/UB-Mannheim/tesseract/wiki
```

### Step 3: Update requirements.txt
```bash
cd backend
pip install -r requirements.txt  # Now includes spaCy
```

### Step 4: Restart Backend
```bash
cd backend
uvicorn main:app --reload
```

## Automatic Setup (Recommended)

Just run:
```bash
setup.bat
```

This will:
1. ✓ Install all Python packages
2. ✓ Download spaCy NLP model
3. ✓ Verify Tesseract installation
4. ✓ Test all components

## Understanding the Analysis Flow

When you upload a bill, here's what should happen:

```
Upload Bill Image
    ↓
[OCR] Tesseract extracts text from image
    ↓ (log: "OCR extraction successful")
[PARSE] Bill parser processes text line-by-line
    ↓
[CLASSIFY] spaCy NLP classifies each line as:
    - room (hospital accommodation)
    - doctor (consultation/surgery)
    - medicine (drugs/injections)
    - lab (tests/scans)
    - procedure (operations)
    - other (unknown charges)
    ↓ (log: "Parsing completed. Items: X")
[EXTRACT] Amounts extracted from each line
    ↓
[RULES] Insurance coverage rules applied
    ↓ (log: "Rules applied. Covered: X, Non-covered: Y")
Show Results
```

## Checking Each Component

### 1. Check OCR (Tesseract)
```bash
cd backend
python -c "import pytesseract; print(pytesseract.get_tesseract_version())"
```

**Expected output:**
```
tesseract 5.x.x
...
```

**If error**: Install Tesseract from https://github.com/UB-Mannheim/tesseract/wiki

---

### 2. Check NLP (spaCy)
```bash
cd backend
python -c "
import spacy
nlp = spacy.load('en_core_web_sm')
doc = nlp('Doctor consultation fee')
print('✓ spaCy model loaded successfully')
print('Tokens:', [t.text for t in doc])
"
```

**Expected output:**
```
✓ spaCy model loaded successfully
Tokens: ['Doctor', 'consultation', 'fee']
```

**If error**: Run `python -m spacy download en_core_web_sm`

---

### 3. Check Classification
```bash
cd backend
python -c "
from services.ai_bill_classifier import classify_line

tests = [
    'Doctor consultation 5000',
    'Room rent ICU 10000',
    'Medicine injection 2000',
    'X-ray scan 1500'
]

for line in tests:
    cat = classify_line(line)
    print(f'{line:30} → {cat}')
"
```

**Expected output:**
```
Doctor consultation 5000       → doctor
Room rent ICU 10000            → room
Medicine injection 2000        → medicine
X-ray scan 1500                → lab
```

---

### 4. Check Amount Extraction
```bash
cd backend
python -c "
from services.bill_parser import _extract_amount

tests = [
    'Room 5000',
    'Doctor 1,234.56',
    'Medicine ₹2,500.00'
]

for line in tests:
    amt = _extract_amount(line)
    print(f'{line:25} → {amt}')
"
```

**Expected output:**
```
Room 5000                    → 5000.0
Doctor 1,234.56              → 1234.56
Medicine ₹2,500.00           → 2500.0
```

---

### 5. Check Full Pipeline
```bash
cd backend
python -c "
from services.ocr import extract_text
from services.bill_parser import parse_bill
from services.insurance_rules import apply_rules

# Test with sample text (bypass OCR for testing)
sample_text = '''
Doctor consultation 5000
Room rent ICU 10000
Medicine and drugs 2000
X-ray scan 1500
Total: 18500
'''

items, total = parse_bill(sample_text)
covered, non_covered, errors = apply_rules(items, 'star-health')

print(f'Items found: {len(items)}')
print(f'Total amount: {total}')
print(f'Covered: {covered}')
print(f'Non-covered: {non_covered}')
print(f'Errors: {errors}')
"
```

**Expected output:**
```
Items found: 4
Total amount: 18500.0
Covered: 18500
Non-covered: 0
Errors: []
```

## Backend Logs to Watch

When analyzing a bill, watch for these messages:

### ✅ Successful Flow
```
[INFO] Starting analysis for plan: star-health, file: bill.jpg
[INFO] Bill saved to uploads/bill.jpg
[INFO] Starting OCR extraction...
[INFO] Image loaded. Size: (2480, 3508), Mode: RGB
[INFO] OCR extraction successful. Extracted 3246 characters
[INFO] OCR completed. Text length: 3246
[INFO] Starting spaCy NLP classification...
[INFO] Parsing completed. Items: 15, Total: 45000.0
[INFO] Applying insurance rules...
[INFO] Rules applied. Covered: 40000, Non-covered: 5000, Errors: 1
[INFO] Analysis completed successfully. Response: 15 items
[INFO] Cleaned up temp file
```

### ❌ OCR Failure
```
[ERROR] Tesseract OCR engine not found
[WARNING] OCR returned empty text
[INFO] Parsing completed. Items: 0, Total: 0.0
```
**Fix**: Install Tesseract

### ❌ spaCy Failure
```
[WARNING] spaCy model en_core_web_sm not found
[INFO] Parsing completed. Items: 0, Total: 0.0
```
**Fix**: Run `python -m spacy download en_core_web_sm`

### ❌ No Amounts Found
```
[INFO] OCR extraction successful. Extracted 2000 characters
[INFO] Parsing completed. Items: 20, Total: 0.0
```
**Issue**: Bill format doesn't match expected patterns
**Action**: Upload different bill or verify bill format

## Most Common Issues

### Issue #1: "ModuleNotFoundError: No module named 'spacy'"
**Cause**: spaCy not installed
**Fix**: 
```bash
pip install spacy==3.7.2
python -m spacy download en_core_web_sm
```

### Issue #2: "Tesseract not found"
**Cause**: Tesseract OCR engine not installed
**Fix**: Download from https://github.com/UB-Mannheim/tesseract/wiki

### Issue #3: Loading screen never ends
**Cause**: Backend not running or not responding
**Fix**: 
```bash
cd backend
uvicorn main:app --reload
```

### Issue #4: Empty results returned
**Cause**: Either OCR extracted no text OR classification failed
**Fix**:
1. Check OCR: Try `test_ocr.py` (see DEBUGGING_GUIDE.md)
2. Check classification: Try `test_spacy.py`
3. Try with different bill image

## Next Steps

1. **Run automatic setup:**
   ```bash
   setup.bat
   ```

2. **Test components:**
   ```bash
   cd backend
   python -c "import spacy; spacy.load('en_core_web_sm'); print('✓ Ready')"
   ```

3. **Start backend:**
   ```bash
   uvicorn main:app --reload
   ```

4. **Try uploading a bill:**
   - Use clear, high-resolution bill image
   - Ensure all numbers are visible
   - Try JPG or PNG format

5. **If still issues:**
   - Check DEBUGGING_GUIDE.md for detailed diagnosis
   - Review backend logs carefully
   - Test individual components

## Still Having Problems?

1. ✓ Did you run `setup.bat`?
2. ✓ Can you see "tesseract 5.x.x" output?
3. ✓ Can you see spaCy model loaded?
4. ✓ Is backend running on `http://localhost:8000`?
5. ✓ Is frontend running on `http://localhost:3000`?
6. ✓ Does `http://localhost:8000/docs` show API docs?

If all above are yes, but still having issues:
- See **DEBUGGING_GUIDE.md** for comprehensive troubleshooting
- Run `check_system.py` (see DEBUGGING_GUIDE.md)
- Try with a simple, clear bill image

---

**Summary**: The most likely issue is missing **spaCy NLP model**. Run `setup.bat` to install everything automatically, or manually run the Quick Fix Checklist above.
