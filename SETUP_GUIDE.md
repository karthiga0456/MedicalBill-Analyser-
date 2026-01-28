# Medical Bill Analyzer - Setup & Troubleshooting Guide

## Prerequisites

This application requires two key external dependencies:
1. **Tesseract OCR** - For scanning/extracting text from bill images
2. **spaCy NLP Model** - For AI-powered medical bill classification

---

## Windows Setup Instructions

### 1. Install Tesseract OCR

Tesseract is the text scanning engine that reads data from your bill images.

**Option A: Download Installer (Recommended)**
1. Download the Windows installer: https://github.com/UB-Mannheim/tesseract/wiki
2. Download version **5.x** or latest (e.g., `tesseract-ocr-w64-setup-v5.x.exe`)
3. Run the installer and note the installation path (default: `C:\Program Files\Tesseract-OCR`)
4. **Important**: During installation, ensure OCR language data is installed

**Option B: Install via Chocolatey**
```bash
choco install tesseract
```

**Option C: Install via Windows Package Manager**
```bash
winget install UB-Mannheim.TesseractOCR
```

**Verify Installation:**
```bash
tesseract --version
```

You should see output like: `tesseract 5.x.x` with language data listed.

---

### 2. Install Python Dependencies

```bash
# Navigate to backend directory
cd "Medical bill analyzer\backend"

# Install required packages
pip install -r requirements.txt
```

**Key packages installed:**
- `pytesseract` - Python wrapper for Tesseract
- `spacy` - NLP library
- `fastapi` - Backend API framework
- `pillow` - Image processing

---

### 3. Download spaCy NLP Model

spaCy is used to classify medical bill line items (room, doctor, medicine, lab, procedure, other).

```bash
# Download the English model
python -m spacy download en_core_web_sm
```

**Verify Installation:**
```bash
python -c "import spacy; nlp = spacy.load('en_core_web_sm'); print('spaCy model loaded successfully')"
```

---

### 4. Configure Tesseract Path (if needed)

If you installed Tesseract in a non-standard location, add this to `backend/services/ocr.py` at the top:

```python
import pytesseract
import os

# If Tesseract is installed at a custom path, uncomment and update:
# pytesseract.pytesseract.pytesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
```

---

## Running the Application

### Backend (FastAPI Server)

```bash
cd "Medical bill analyzer\backend"
uvicorn main:app --reload
```

Server runs at: `http://localhost:8000`
API endpoint: `POST http://localhost:8000/analyze`

### Frontend (Next.js)

```bash
cd "Medical bill analyzer\frontend"
npm run dev
# or
pnpm dev
```

Frontend runs at: `http://localhost:3000`

---

## Troubleshooting

### ❌ "Tesseract OCR engine not found"

**Error in logs:**
```
Tesseract OCR engine not found. Install via: apt-get install tesseract-ocr
```

**Solution:**
1. Install Tesseract from the official installer (see step 1 above)
2. Verify installation: `tesseract --version`
3. If installed in custom path, set in `ocr.py`: 
   ```python
   pytesseract.pytesseract.pytesseract_cmd = r'C:\path\to\tesseract.exe'
   ```

---

### ❌ "spaCy model en_core_web_sm not found"

**Error in logs:**
```
Warning: spaCy model en_core_web_sm not found. Install with: python -m spacy download en_core_web_sm
```

**Solution:**
```bash
python -m spacy download en_core_web_sm
```

The system will fall back to keyword matching if the model is missing, but classification accuracy will be lower.

---

### ❌ "OCR returned empty text"

**Symptoms:**
- Backend returns `total_bill_amount: null`
- No items extracted
- Empty `raw_text_snippet`

**Causes & Solutions:**
1. **Poor image quality**: Try uploading a higher-resolution bill image
2. **Image format issues**: Ensure file is PNG, JPG, or PDF
3. **Tesseract not configured**: Verify Tesseract installation (see step 1)
4. **Scanned vs. PDF**: OCR works best on scanned images; if bill is already a PDF with embedded text, it may not extract properly

**Test OCR Locally:**
```python
from PIL import Image
import pytesseract

# Test with your bill image
image = Image.open('path/to/bill.jpg')
text = pytesseract.image_to_string(image)
print(text)
```

---

### ❌ "ModuleNotFoundError: No module named 'spacy'"

**Solution:**
```bash
pip install spacy==3.7.2
python -m spacy download en_core_web_sm
```

---

### ❌ Bill Analysis Hangs or Times Out

**Symptoms:**
- Loading screen shows for more than 2 minutes
- Request returns 504 error

**Causes:**
- Very large image file (>10MB)
- Slow system performance
- Network latency

**Solutions:**
1. Compress bill image before uploading (< 5MB recommended)
2. Increase timeout in `frontend/app/analysis/page.tsx`:
   ```typescript
   signal: AbortSignal.timeout(600000) // 10 minutes instead of 5
   ```

---

### ✅ Verify Full Setup

Run this test to confirm everything is working:

```bash
cd backend
python -c "
from services.ocr import extract_text
from services.ai_bill_classifier import classify_line
from services.bill_parser import parse_bill

# Test spaCy
test_line = 'Doctor consultation fee'
category = classify_line(test_line)
print(f'✓ spaCy working. Test line classified as: {category}')

# Test amount extraction
from services.bill_parser import _extract_amount
amount = _extract_amount('Room rent 5,000.00')
print(f'✓ Amount extraction working. Extracted: {amount}')

print('✓ All AI systems ready!')
"
```

---

## Quick Diagnosis

**To identify the exact problem:**

1. Check backend logs while analyzing a bill:
   ```bash
   # Look for these messages in the console output
   # ✓ "Starting OCR extraction"
   # ✓ "OCR extraction successful"
   # ✓ "Parsing completed"
   # ✓ "Rules applied"
   ```

2. Check if error is from:
   - **OCR**: No text extracted → Install/configure Tesseract
   - **Parsing**: Text extracted but no items → Check spaCy model
   - **Rules**: Items extracted but wrong amounts → Check regex in `_extract_amount()`

3. Enable detailed logging by changing in `backend/main.py`:
   ```python
   logging.basicConfig(level=logging.DEBUG)  # More verbose output
   ```

---

## System Requirements

- **Python**: 3.10+
- **RAM**: 2GB minimum (4GB+ recommended for spaCy)
- **Disk**: 500MB free space (for Tesseract + spaCy model)
- **Internet**: Required for initial downloads (Tesseract, spaCy model)

---

## Support

If issues persist:
1. Check the error message in browser console (F12)
2. Review backend logs in terminal
3. Verify Tesseract and spaCy installations
4. Try with a different bill image (simpler/clearer)
