# Medical Bill Analyzer

A professional AI-powered application that analyzes medical bills using OCR (Optical Character Recognition) and NLP (Natural Language Processing) to identify billing errors and estimate insurance coverage.

## Features

✨ **AI-Powered Analysis**
- **OCR Scanning**: Extract text from medical bills using Tesseract
- **NLP Classification**: Categorize charges using spaCy (room, doctor, medicine, lab, procedure)
- **Insurance Rules**: Apply coverage rules based on insurance plan

📊 **Professional Dashboard**
- Real-time analysis with animated loading states
- Detailed breakdown of charges by category
- Insurance coverage summary
- Itemized bill analysis

🛡️ **Security & Privacy**
- No data stored without consent
- Local processing with secure API
- HIPAA-conscious design

## Quick Start

### Prerequisites
- **Python 3.10+**
- **Node.js 18+** (for frontend)
- **Tesseract OCR** (system dependency)
- **spaCy NLP Model** (AI classification)

### 1. Automatic Setup (Windows)
```bash
# Run the setup script
setup.bat
```

### 2. Manual Setup

**Install backend dependencies:**
```bash
cd backend
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

**Install Tesseract OCR:**
- Download from: https://github.com/UB-Mannheim/tesseract/wiki
- Or use: `choco install tesseract` (Chocolatey)
- Or use: `winget install UB-Mannheim.TesseractOCR` (Windows Package Manager)

**Install frontend dependencies:**
```bash
cd frontend
npm install  # or: pnpm install
```

### 3. Run Application

**Terminal 1 - Backend API Server:**
```bash
cd backend
uvicorn main:app --reload
# Server runs on http://localhost:8000
```

**Terminal 2 - Frontend Web App:**
```bash
cd frontend
npm run dev  # or: pnpm dev
# App runs on http://localhost:3000
```

**Open in browser:**
```
http://localhost:3000
```

## How It Works

### Analysis Pipeline

```
1. User uploads bill image
         ↓
2. OCR extracts text (Tesseract)
         ↓
3. spaCy NLP classifies each line
         ↓
4. Amounts extracted and validated
         ↓
5. Insurance rules applied
         ↓
6. Results displayed with breakdown
```

### Supported Insurance Plans
- Star Health
- HDFC ERGO
- ICICI Lombard
- Government – Ayushman Bharat
- Employer Provided
- No Insurance

## File Structure

```
Medical bill analyzer/
├── backend/                          # FastAPI server
│   ├── main.py                      # API endpoint (/analyze)
│   ├── services/
│   │   ├── ocr.py                  # Tesseract OCR wrapper
│   │   ├── ai_bill_classifier.py   # spaCy NLP classifier
│   │   ├── bill_parser.py          # Bill parsing + amount extraction
│   │   └── insurance_rules.py      # Coverage calculation
│   ├── requirements.txt             # Python dependencies
│   └── uploads/                     # Temporary bill storage
│
├── frontend/                        # Next.js web app
│   ├── app/
│   │   ├── page.tsx               # Upload page
│   │   └── analysis/page.tsx      # Results page
│   ├── components/
│   │   └── ui/                    # shadcn/ui components
│   ├── package.json
│   └── next.config.mjs
│
├── setup.bat                       # Windows setup script
├── SETUP_GUIDE.md                 # Detailed setup instructions
├── DEBUGGING_GUIDE.md             # Troubleshooting guide
└── README.md                      # This file
```

## Troubleshooting

### "Tesseract OCR engine not found"
Install Tesseract from: https://github.com/UB-Mannheim/tesseract/wiki

### "spaCy model not found"
```bash
python -m spacy download en_core_web_sm
```

### "Failed to fetch from localhost:8000"
- Ensure backend is running: `uvicorn main:app --reload`
- Check if port 8000 is available

### Analysis returns empty results
See [DEBUGGING_GUIDE.md](DEBUGGING_GUIDE.md) for step-by-step diagnosis

## API Reference

### POST /analyze

Extract and analyze medical bill.

**Request:**
```bash
curl -X POST http://localhost:8000/analyze \
  -F "insurance_plan=star-health" \
  -F "bill=@bill.jpg"
```

**Parameters:**
- `insurance_plan` (required): Insurance provider key
- `bill` (required): Bill image file (PNG/JPG/PDF)
- `summary` (optional): Visit summary file

**Response:**
```json
{
  "insurance_plan": "star-health",
  "total_bill_amount": 45000.0,
  "covered_amount": 40000.0,
  "non_covered_amount": 5000.0,
  "you_pay": 5000.0,
  "billing_errors": [
    "Room rent exceeds insurance limit"
  ],
  "items": [
    {
      "description": "Doctor consultation",
      "category": "doctor",
      "amount": 5000.0
    }
  ],
  "raw_text_snippet": "..."
}
```

## Performance

**Processing Times** (typical):
- OCR extraction: 2-5 seconds
- NLP classification: 1-2 seconds
- Insurance rules: <1 second
- **Total: 3-8 seconds**

**Recommended Image Size:**
- Max file size: 10MB
- Format: PNG, JPG, or PDF
- Resolution: 200+ DPI for best results

## Technology Stack

**Backend:**
- FastAPI (Python web framework)
- Tesseract (OCR engine)
- spaCy (NLP/ML library)
- Pillow (image processing)

**Frontend:**
- Next.js 16 (React framework)
- TypeScript
- Tailwind CSS
- shadcn/ui (component library)

## Security Considerations

- **No data storage**: Bills are temporarily stored during processing only
- **CORS enabled**: Limited to localhost for development
- **No external AI**: All processing happens locally
- **File cleanup**: Temporary files deleted after analysis

## Development

### Enable Debug Logging
Edit `backend/main.py`:
```python
logging.basicConfig(level=logging.DEBUG)
```

### Test Individual Components
See [DEBUGGING_GUIDE.md](DEBUGGING_GUIDE.md) for test scripts

### Run Tests
```bash
# Frontend
cd frontend
npm run test

# Backend
cd backend
pytest
```

## Documentation

- **[SETUP_GUIDE.md](SETUP_GUIDE.md)** - Detailed installation and configuration
- **[DEBUGGING_GUIDE.md](DEBUGGING_GUIDE.md)** - Troubleshooting and component testing
- **API Docs** - http://localhost:8000/docs (when server running)

## License

Proprietary - Medical Bill Analyzer

## Support

For issues:
1. Check [DEBUGGING_GUIDE.md](DEBUGGING_GUIDE.md) for common problems
2. Review backend logs for error messages
3. Test individual components using scripts in debugging guide
4. Verify all system dependencies are installed

## Future Enhancements

- [ ] Multi-file bill support
- [ ] Batch processing
- [ ] Historical tracking
- [ ] Appeal letter generation
- [ ] Integration with insurance APIs
- [ ] Mobile app
