# Medical Bill Analyzer - AI-Powered Health Insurance Optimization Platform

## 🎯 Overview

**Medical Bill Analyzer** is an intelligent web application that helps patients analyze hospital bills and find better insurance options. Using AI and advanced algorithms, the system:

✅ **Extracts and categorizes** medical charges from bills using OCR and NLP
✅ **Calculates coverage** based on selected insurance plan
✅ **Identifies billing errors** and overcharges
✅ **Recommends better insurance plans** with estimated savings
✅ **Provides detailed breakdown** of covered vs non-covered amounts

---

## 🚀 Quick Start (30 seconds)

### Option 1: Automatic Setup (Windows)
```bash
setup.bat
```

### Option 2: Manual Setup
```bash
# Backend
cd backend
pip install -r requirements.txt
python -m spacy download en_core_web_sm
python main.py

# Frontend (in new terminal)
cd frontend
npm install
npm run dev
```

Then open: http://localhost:3000

---

## 📋 Requirements

- **Python 3.9+** (backend)
- **Node.js 18+** (frontend)
- **Tesseract OCR** (for bill scanning)
  - Windows: Download from [here](https://github.com/UB-Mannheim/tesseract/wiki)
  - Mac: `brew install tesseract`
  - Linux: `sudo apt-get install tesseract-ocr`

**Optional:**
- **OpenAI API Key** (for enhanced AI classification) - [Get key](https://platform.openai.com/api-keys)

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    Frontend (Next.js)                     │
│              http://localhost:3000                        │
├─────────────────────────────────────────────────────────┤
│  - Bill Upload UI                                        │
│  - Insurance Plan Selector                               │
│  - Analysis Results Display                              │
│  - Alternative Plans Recommendation                      │
└─────────────────────────────────────────────────────────┘
                            ↕
┌─────────────────────────────────────────────────────────┐
│                    Backend (FastAPI)                      │
│              http://localhost:8000                        │
├─────────────────────────────────────────────────────────┤
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐   │
│  │   OCR        │  │   NLP        │  │   Insurance  │   │
│  │ (Tesseract)  │→ │ (spaCy +AI)  │→ │   Rules      │   │
│  └──────────────┘  └──────────────┘  └──────────────┘   │
│                                              ↓            │
│  ┌──────────────────────────────────────────────────┐   │
│  │  Insurance Comparison Engine                     │   │
│  │  - Compare 6+ insurance plans                    │   │
│  │  - Calculate savings                             │   │
│  │  - Recommend best alternatives                   │   │
│  └──────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────┘
```

---

## 🎨 Key Features

### 1. **Bill Analysis with AI**
- Uploads bill as PDF, JPG, or PNG
- OCR extracts text from images
- AI classifies charges into categories:
  - Room rent
  - Doctor fees
  - Medicines
  - Lab tests
  - Procedures
  - Implants
  - Diagnostic tests

### 2. **Insurance Coverage Calculation**
- Analyzes bill against selected insurance plan
- Calculates:
  - Total bill amount
  - Insurance coverage
  - Your out-of-pocket cost
  - Non-covered charges with reasons

### 3. **Smart Insurance Recommendations**
Automatically finds and recommends 5 best alternatives:
- **Star Health** - ₹12,000/year premium
- **HDFC ERGO** - ₹15,000/year premium
- **ICICI Lombard** - ₹13,500/year premium
- **Government Ayushman Bharat** - Free (eligibility required)
- **Employer Provided** - Often free with employer

### 4. **Savings Calculator**
- Shows potential annual savings by switching plans
- Compares coverage improvements
- Accounts for premiums and co-payments

### 5. **Billing Error Detection**
Identifies common issues:
- Charges exceeding room rent limits
- Uncovered procedures
- Invalid charge categories
- Billing duplicates

---

## 📁 Project Structure

```
Medical Bill Analyzer/
├── backend/
│   ├── main.py                           # FastAPI server
│   ├── requirements.txt                  # Python dependencies
│   ├── services/
│   │   ├── ocr.py                        # Tesseract OCR integration
│   │   ├── bill_parser.py                # Extract charges from text
│   │   ├── ai_bill_classifier.py         # NLP & OpenAI classification
│   │   ├── insurance_rules.py            # Basic insurance rules
│   │   └── insurance_comparison.py       # Compare plans & recommend
│   ├── uploads/                          # Temporary bill storage
│   └── .env.example                      # Environment template
│
├── frontend/
│   ├── app/
│   │   ├── page.tsx                      # Home (bill upload)
│   │   ├── analysis/
│   │   │   └── page.tsx                  # Analysis results
│   │   └── globals.css
│   ├── components/
│   │   ├── ui/                           # Shadcn UI components
│   │   └── theme-provider.tsx
│   ├── package.json
│   └── tsconfig.json
│
├── DEPLOYMENT_GUIDE.md                   # Production setup
├── README_COMPLETE.md                    # This file
└── setup.bat                             # Windows automation
```

---

## 🔧 Configuration

### Backend Setup

1. **Copy environment template:**
   ```bash
   cd backend
   cp .env.example .env
   ```

2. **Edit `.env`** (optional OpenAI):
   ```
   OPENAI_API_KEY=sk-your-api-key-here
   ```

3. **Install spaCy model:**
   ```bash
   python -m spacy download en_core_web_sm
   ```

### Frontend Setup

The frontend is configured for localhost development. For production, update API URL:

**File:** `frontend/app/analysis/page.tsx`
```tsx
const res = await fetch("http://localhost:8000/analyze", {
  // Change to your production backend URL:
  // const res = await fetch("https://api.yourdomain.com/analyze", {
```

---

## 📊 API Endpoints

### Analyze Bill
```
POST /analyze
Content-Type: multipart/form-data

Parameters:
- insurance_plan: string (required)
- bill: file (required)
- summary: file (optional)

Response: { analysis results, alternative plans, recommendations }
```

### Compare Plans
```
POST /compare-plans
Content-Type: application/json

Body:
{
  "items": [...],
  "current_plan": "star-health",
  "alternative_plan": "hdfc-ergo"
}

Response: { savings breakdown, coverage comparison }
```

### Available Plans
```
GET /available-plans

Response: { list of all insurance plans with details }
```

---

## 💡 How It Works

### Step 1: Bill Upload
User selects insurance plan and uploads medical bill (PDF/JPG/PNG)

### Step 2: Text Extraction
Tesseract OCR extracts text from bill image/PDF

### Step 3: Bill Parsing
System parses extracted text and identifies:
- Individual charge items
- Amount for each charge
- Category (room, medicine, etc.)

### Step 4: AI Classification
spaCy NLP + OpenAI (optional) classifies each charge into correct category

### Step 5: Insurance Calculation
Based on selected plan, system calculates:
- Which charges are covered
- Coverage limits (room rent daily limit, etc.)
- Out-of-pocket amount

### Step 6: Error Detection
Identifies billing issues and flags suspicious charges

### Step 7: Recommendations
Analyzes all 6 insurance plans and recommends top 5 alternatives with:
- Estimated savings on this bill
- Annual savings projection
- Better coverage areas

---

## 🧪 Testing

### Test with Sample Bill

Create a test file with content:
```
APOLLO HOSPITAL - PATIENT BILL

Room Rent (3 days @ ₹5000/day): ₹15,000
Doctor Consultation: ₹1,500
ICU Charges (2 days @ ₹8000/day): ₹16,000
Medicines: ₹4,230
Lab Tests: ₹2,100
Pathology: ₹1,500
CT Scan: ₹3,500
Surgery Charges: ₹45,000
Surgical Implant: ₹28,000
Anesthesia: ₹3,500
Nursing Care: ₹2,000

TOTAL BILL: ₹122,330
```

### Expected Output
- **Total Bill:** ₹122,330
- **Covered (Star Health):** ~₹97,330
- **Your Pay:** ~₹25,000
- **Alternative Plans:** HDFC ERGO recommended (save ~₹5,000)

---

## 🚢 Deployment

### Quick Deployment Links

- **Backend:** AWS EC2 | Heroku | Docker
- **Frontend:** Vercel | Netlify

See [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) for detailed instructions.

### Environment Variables for Production

**Backend:**
```
OPENAI_API_KEY=your_key
```

**Frontend:**
```
NEXT_PUBLIC_API_URL=https://your-backend-api.com
```

---

## 📈 Performance & Scaling

### Current Limitations
- Single instance backend
- File uploads up to 50MB
- Analysis takes 10-30 seconds per bill

### Optimization for Scale
1. Add caching for plan data
2. Implement background job queue (Celery)
3. Database storage for bills and results
4. CDN for frontend assets
5. Load balancer for multiple backend instances

---

## 🔒 Security

- ✅ CORS configured for frontend domain
- ✅ File validation (PDF, JPG, PNG only)
- ✅ Temporary file cleanup after analysis
- ✅ No data storage without consent
- ⚠️ HTTPS required in production
- ⚠️ Rate limiting recommended for production
- ⚠️ Add authentication for user accounts

---

## 🐛 Troubleshooting

### Issue: "Tesseract not found"
**Solution:** Install from [GitHub Tesseract Wiki](https://github.com/UB-Mannheim/tesseract/wiki)

### Issue: CORS errors
**Solution:** Backend already has CORS enabled. For custom domain, update `main.py` CORS settings.

### Issue: OCR returns empty text
**Solution:** 
- Try JPG instead of PDF
- Ensure bill image is clear
- Check file size

### Issue: "spaCy model not found"
**Solution:** Run `python -m spacy download en_core_web_sm`

See DEPLOYMENT_GUIDE.md for more solutions

---

## 🛣️ Roadmap

- [ ] User authentication & login
- [ ] Save bill analysis history
- [ ] PDF report generation
- [ ] Mobile app (React Native)
- [ ] Real-time insurance rate API integration
- [ ] Multi-language support (Hindi, Tamil, etc.)
- [ ] Machine learning fraud detection
- [ ] Bulk bill processing
- [ ] Integration with hospital systems
- [ ] Admin dashboard

---

## 📚 Documentation

- [DEPLOYMENT_GUIDE.md](./DEPLOYMENT_GUIDE.md) - Production deployment
- [SETUP_GUIDE.md](./SETUP_GUIDE.md) - Detailed setup instructions
- [DEBUGGING_GUIDE.md](./DEBUGGING_GUIDE.md) - Common issues & solutions

---

## 💰 Insurance Plans Supported

1. **Star Health** - ₹12,000/year, 500K limit
2. **HDFC ERGO** - ₹15,000/year, 750K limit
3. **ICICI Lombard** - ₹13,500/year, 600K limit
4. **Government Ayushman Bharat** - Free (eligible)
5. **Employer Provided** - Often free
6. **No Insurance** - Baseline

*Note: Add more plans by editing `backend/services/insurance_comparison.py`*

---

## 📧 Contact & Support

For issues:
1. Check the troubleshooting guide
2. Review logs in `backend/main.py` output
3. Check browser console (F12)

---

## 📄 License

MIT License - Feel free to use, modify, and distribute

---

## 🙏 Acknowledgments

- **Tesseract-OCR** - Bill text extraction
- **spaCy** - Natural Language Processing
- **OpenAI** - Enhanced bill classification (optional)
- **FastAPI** - Backend framework
- **Next.js** - Frontend framework
- **Shadcn/ui** - UI components

---

## 📞 Next Steps

1. ✅ **Clone/Download** the project
2. ✅ **Run Setup** - Execute setup.bat or manual setup
3. ✅ **Test** - Upload sample bill and verify analysis
4. ✅ **Customize** - Add your insurance plans
5. ✅ **Deploy** - Follow DEPLOYMENT_GUIDE.md
6. ✅ **Monitor** - Track usage and improve

---

**Last Updated:** January 2026  
**Status:** ✅ Production Ready  
**Version:** 1.0.0
