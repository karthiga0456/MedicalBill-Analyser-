# Medical Bill Analyzer - Debugging Guide

## How to Diagnose Analysis Issues

### Step 1: Check Backend Server Status

1. **Verify Backend is Running**
   ```bash
   # Terminal 1: Start backend
   cd "Medical bill analyzer\backend"
   uvicorn main:app --reload
   ```
   
   You should see:
   ```
   INFO:     Uvicorn running on http://127.0.0.1:8000
   ```

2. **Test Backend is Reachable**
   ```
   Open browser: http://localhost:8000/docs
   ```
   You should see the FastAPI interactive API documentation

---

### Step 2: Check Frontend Connection

1. **Verify Frontend is Running**
   ```bash
   # Terminal 2: Start frontend
   cd "Medical bill analyzer\frontend"
   npm run dev  # or: pnpm dev
   ```
   
   You should see:
   ```
   ➜  Local:   http://localhost:3000
   ```

2. **Open Application**
   ```
   Open browser: http://localhost:3000
   ```

---

### Step 3: Check Browser Console for Errors

1. Open browser Developer Tools: **F12**
2. Click **Console** tab
3. Look for red error messages
4. Common errors:
   - `Failed to fetch from http://localhost:8000` → Backend not running
   - `CORS error` → Backend CORS not configured correctly
   - `Network timeout` → Backend taking too long (AI processing issue)

---

### Step 4: Monitor Backend Logs

While analyzing a bill, watch the backend terminal for these log messages:

**Successful flow:**
```
[INFO] Starting analysis for plan: star-health, file: bill.jpg
[INFO] Bill saved to uploads/bill.jpg
[INFO] Starting OCR extraction (may take a few seconds)...
[INFO] Image loaded. Size: (2480, 3508), Mode: RGB
[INFO] OCR extraction successful. Extracted 3246 characters
[INFO] OCR completed. Text length: 3246
[INFO] Starting spaCy NLP classification...
[INFO] Parsing completed. Items: 15, Total: 45000.0
[INFO] Applying insurance rules...
[INFO] Rules applied. Covered: 40000, Non-covered: 5000, Errors: 1
[INFO] Analysis completed successfully. Response: 15 items
[INFO] Cleaned up temp file: uploads/bill.jpg
```

**Error flow - OCR Issue:**
```
[ERROR] Tesseract OCR engine not found. Install from: https://github.com/UB-Mannheim/tesseract/wiki
[WARNING] OCR returned empty text
[INFO] Parsing completed. Items: 0, Total: 0.0
```
**Action**: Install Tesseract from SETUP_GUIDE.md

**Error flow - spaCy Issue:**
```
[WARNING] spaCy model en_core_web_sm not found
[INFO] Parsing completed. Items: 0, Total: 0.0  # Classification fails, no items extracted
```
**Action**: Run `python -m spacy download en_core_web_sm`

**Error flow - No Amount Extraction:**
```
[INFO] OCR extraction successful. Extracted 2000 characters
[INFO] Parsing completed. Items: 20, Total: 0.0  # Items created but no amounts
```
**Action**: Bill format may not match expected pattern, check OCR output

---

### Step 5: Test Individual Components

#### Test OCR Extraction
```python
# File: test_ocr.py
from PIL import Image
import pytesseract

# Test with your bill image
image = Image.open('path/to/your/bill.jpg')
text = pytesseract.image_to_string(image)
print("Extracted text length:", len(text))
print("First 500 characters:")
print(text[:500])
```

Run:
```bash
cd backend
python test_ocr.py
```

#### Test spaCy Classification
```python
# File: test_spacy.py
from services.ai_bill_classifier import classify_line

test_lines = [
    "Doctor consultation fee 5000",
    "Room rent ICU 10000",
    "Medicine and injection 2000",
    "X-ray lab test 1500",
]

for line in test_lines:
    category = classify_line(line)
    print(f"'{line}' → {category}")
```

Run:
```bash
cd backend
python test_spacy.py
```

Expected output:
```
'Doctor consultation fee 5000' → doctor
'Room rent ICU 10000' → room
'Medicine and injection 2000' → medicine
'X-ray lab test 1500' → lab
```

#### Test Amount Extraction
```python
# File: test_amounts.py
from services.bill_parser import _extract_amount

test_lines = [
    "Doctor consultation 5000",
    "Room rent 1,234.56",
    "Medicine: ₹2,500.00",
    "No amount here",
]

for line in test_lines:
    amount = _extract_amount(line)
    print(f"'{line}' → {amount}")
```

Run:
```bash
cd backend
python test_amounts.py
```

Expected output:
```
'Doctor consultation 5000' → 5000.0
'Room rent 1,234.56' → 1234.56
'Medicine: ₹2,500.00' → 2500.0
'No amount here' → None
```

---

### Step 6: Test Full Analysis Flow

#### Via API (using curl or Postman)
```bash
# Create a test request
curl -X POST http://localhost:8000/analyze \
  -F "insurance_plan=star-health" \
  -F "bill=@path/to/bill.jpg"
```

#### Via Frontend UI
1. Open http://localhost:3000
2. Select insurance plan
3. Upload bill image
4. Click "Analyze Bill"
5. Watch for loading screen → results OR error message

---

## Common Issues & Solutions

### ❌ Loading screen never goes away

**Symptoms:**
- Spinner keeps spinning indefinitely
- No error message after 5 minutes

**Diagnosis:**
1. Check backend logs - is anything being logged?
2. Open browser Network tab (F12 → Network)
3. Is the request to `/analyze` still pending?

**Solutions:**
- **Backend not running**: Start backend with `uvicorn main:app --reload`
- **Backend crashed**: Check terminal for error messages, restart
- **Network issue**: Check if `localhost:8000` is reachable
- **CORS issue**: Check if you see CORS error in browser console
- **Timeout**: Try with smaller image file (<5MB)

---

### ❌ Error: "Insurance plan is required"

**Cause**: No insurance plan selected

**Solution**: Select an insurance plan from the dropdown before uploading

---

### ❌ Error: "Bill file is empty"

**Cause**: File upload failed or file is corrupted

**Solutions:**
1. Try a different bill image
2. Check file size (should be <10MB)
3. Ensure file is valid PNG/JPG/PDF

---

### ❌ Backend returns empty items array

**Symptoms:**
```json
{
  "items": [],
  "total_bill_amount": null,
  "billing_errors": []
}
```

**Causes:**
1. OCR didn't extract text (Tesseract issue)
2. spaCy model not found (AI classification issue)
3. Image quality too poor

**Solutions:**
1. Check backend logs for "OCR extraction successful"
2. If not, verify Tesseract: `tesseract --version`
3. Test OCR locally with `test_ocr.py` script
4. Try with higher-quality bill image

---

### ❌ Backend takes 10+ seconds

**Symptoms:**
- Loading screen shows for >10 seconds
- Eventually succeeds OR times out

**Causes:**
- Large image file (5-10MB)
- Slow system (low RAM, old CPU)
- Network latency

**Solutions:**
1. Compress image before uploading (< 5MB)
2. Use JPG instead of PNG
3. Increase timeout in `frontend/app/analysis/page.tsx`:
   ```typescript
   signal: AbortSignal.timeout(600000) // 10 minutes
   ```

---

### ❌ CORS Error in Browser

**Error message:**
```
Access to XMLHttpRequest at 'http://localhost:8000/analyze' from origin 'http://localhost:3000' 
has been blocked by CORS policy
```

**Solutions:**
1. Verify backend is running with CORS enabled (check `main.py`)
2. Check frontend is accessing correct backend URL: `http://localhost:8000`
3. Make sure backend has these CORS origins allowed:
   ```python
   allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"]
   ```

---

## Enable Verbose Logging

To see more detailed logs, edit `backend/main.py`:

```python
# Change from:
logging.basicConfig(level=logging.INFO)

# To:
logging.basicConfig(level=logging.DEBUG)
```

Restart backend to see debug logs.

---

## Performance Benchmarks

**Expected Processing Time** (with normal image):
- OCR extraction: 2-5 seconds
- spaCy classification: 1-2 seconds
- Insurance rules: <1 second
- **Total: 3-8 seconds**

If significantly slower, check:
1. Image file size (compress if >5MB)
2. System resources (RAM, CPU)
3. First-time spaCy model loading (slower on first run)

---

## Still Not Working?

1. **Collect information:**
   - Screenshot of error message
   - Full backend log output (copy-paste from terminal)
   - Browser console errors (F12 → Console)
   - Browser Network tab showing `/analyze` request response

2. **Follow these steps in order:**
   1. Verify Python 3.10+ installed: `python --version`
   2. Verify Tesseract installed: `tesseract --version`
   3. Verify spaCy model: `python -c "import spacy; spacy.load('en_core_web_sm')"`
   4. Restart both frontend and backend
   5. Try with a simple, clear bill image (not complex PDF)

3. **If still stuck:**
   - Check SETUP_GUIDE.md for detailed installation steps
   - Run `setup.bat` to reinstall all dependencies
   - Try on a different machine if available

---

## Quick Health Check Script

Save as `check_system.py` in backend directory:

```python
#!/usr/bin/env python
"""Quick health check for Medical Bill Analyzer setup"""

def check():
    print("Medical Bill Analyzer - System Check")
    print("=" * 50)
    
    # Check Python
    import sys
    print(f"[✓] Python {sys.version.split()[0]}")
    
    # Check packages
    try:
        import fastapi
        print("[✓] FastAPI installed")
    except:
        print("[✗] FastAPI missing")
        return False
    
    try:
        import spacy
        print("[✓] spaCy installed")
        nlp = spacy.load('en_core_web_sm')
        print("[✓] spaCy model loaded")
    except Exception as e:
        print(f"[!] spaCy issue: {e}")
    
    try:
        import pytesseract
        from PIL import Image
        pytesseract.get_tesseract_version()
        print("[✓] Tesseract OCR working")
    except Exception as e:
        print(f"[✗] Tesseract issue: {e}")
        return False
    
    print("=" * 50)
    print("[✓] System is ready!")
    return True

if __name__ == "__main__":
    check()
```

Run with:
```bash
python check_system.py
```
