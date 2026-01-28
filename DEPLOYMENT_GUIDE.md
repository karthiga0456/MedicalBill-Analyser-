# Complete Setup & Deployment Guide

## Overview
This Medical Bill Analyzer is a full-stack web application that uses AI to analyze hospital bills and compare insurance plans. It includes:
- **Backend**: FastAPI server with OCR, AI classification, and insurance comparison logic
- **Frontend**: Next.js React application with bill upload and analysis results UI
- **AI Features**: OpenAI integration for smart bill analysis (optional), spaCy NLP for fallback

---

## Prerequisites

### System Requirements
- Python 3.9+ (for backend)
- Node.js 18+ (for frontend)
- Tesseract OCR engine (for bill text extraction)
- 2GB+ RAM recommended

### Required Software
1. **Python**: [Download](https://www.python.org/downloads/)
2. **Node.js**: [Download](https://nodejs.org/)
3. **Tesseract OCR**: 
   - Windows: [Download installer](https://github.com/UB-Mannheim/tesseract/wiki)
   - Mac: `brew install tesseract`
   - Linux: `sudo apt-get install tesseract-ocr`

---

## Backend Setup

### Step 1: Install Python Dependencies
```bash
cd backend
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### Step 2: Setup Environment Variables
```bash
# Copy the example file
cp .env.example .env

# Edit .env and add your OpenAI API key (optional but recommended)
# OPENAI_API_KEY=sk-...
```

### Step 3: Run Backend Server
```bash
python main.py
# Or with uvicorn directly:
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend will start at: `http://localhost:8000`

**Available Endpoints:**
- `GET /health` - Health check
- `GET /available-plans` - List all insurance plans
- `POST /analyze` - Analyze a medical bill
- `POST /compare-plans` - Compare two insurance plans

---

## Frontend Setup

### Step 1: Install Node Dependencies
```bash
cd frontend
npm install
# or with pnpm:
pnpm install
```

### Step 2: Configure Backend URL (if needed)
In `frontend/app/analysis/page.tsx`, verify the backend URL matches:
```tsx
const res = await fetch("http://localhost:8000/analyze", { ... })
```

### Step 3: Run Frontend Development Server
```bash
npm run dev
# or with pnpm:
pnpm dev
```

Frontend will start at: `http://localhost:3000`

---

## Full Setup Automation (Windows)

Run the provided `setup.bat` file which handles:
```bash
setup.bat
```

This will:
1. Check Python installation
2. Install Python dependencies
3. Install Node dependencies
4. Start both backend and frontend servers

---

## Testing the Application

### Basic Flow:
1. Open http://localhost:3000 in your browser
2. Select an insurance plan
3. Upload a medical bill (PDF, JPG, or PNG)
4. (Optional) Upload visit summary
5. Click "Analyze Bill"
6. View results including:
   - Total bill amount
   - Insurance coverage
   - Your out-of-pocket amount
   - Alternative insurance recommendations
   - Itemized charge breakdown

### Test with Sample Bills
Create a test bill PDF or image with medical charges. Example content:
```
Hospital Bill

Room Rent (2 days @ ₹5000/day): ₹10,000
Doctor Consultation: ₹1,500
Medicines: ₹2,345
Lab Tests: ₹3,200
Surgery Charges: ₹50,000
Implant: ₹30,000

Total: ₹96,045
```

---

## API Documentation

### 1. Analyze Bill
**POST** `/analyze`

Request:
```
Form Data:
- insurance_plan: string (required) - Plan ID
- bill: file (required) - Bill PDF/image
- summary: file (optional) - Visit summary
```

Response:
```json
{
  "insurance_plan": "star-health",
  "total_bill_amount": 96045,
  "covered_amount": 75000,
  "non_covered_amount": 21045,
  "you_pay": 21045,
  "billing_errors": [],
  "items": [
    {
      "description": "Room Rent",
      "category": "room",
      "amount": 10000
    },
    ...
  ],
  "alternative_plans": [
    {
      "plan_id": "hdfc-ergo",
      "plan_name": "HDFC ERGO Health Insurance",
      "your_out_of_pocket": 15000,
      "coverage_improvement": 10000,
      "estimated_annual_savings": 80000,
      "recommendation": "Highly Recommended"
    },
    ...
  ]
}
```

### 2. Compare Plans
**POST** `/compare-plans`

Request:
```json
{
  "items": [...],
  "current_plan": "star-health",
  "alternative_plan": "hdfc-ergo"
}
```

Response:
```json
{
  "current_plan": {
    "name": "Star Health Insurance",
    "coverage": 75000,
    "your_pay": 21045,
    "annual_premium": 12000
  },
  "alternative_plan": {
    "name": "HDFC ERGO Health Insurance",
    "coverage": 81000,
    "your_pay": 15045,
    "annual_premium": 15000
  },
  "savings_on_this_bill": {
    "amount": -6000,
    "coverage_improvement": 6000
  },
  "estimated_annual_savings": 9000
}
```

### 3. Get Available Plans
**GET** `/available-plans`

Response:
```json
{
  "plans": [
    {
      "id": "star-health",
      "name": "Star Health Insurance",
      "provider": "Star Health",
      "room_limit": 5000,
      "medicine_coverage": true,
      "annual_limit": 500000,
      "annual_premium": 12000
    },
    ...
  ]
}
```

---

## Deployment

### Deploy Backend (to Production)

#### Option 1: AWS EC2
```bash
# 1. Launch EC2 instance (Ubuntu 22.04)
# 2. SSH into instance
ssh -i your-key.pem ubuntu@your-instance-ip

# 3. Install dependencies
sudo apt-get update
sudo apt-get install python3-pip python3-venv tesseract-ocr
sudo apt-get install nodejs npm

# 4. Clone repository and setup
git clone your-repo-url
cd Medical bill analyzer/backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_sm

# 5. Setup environment variables
nano .env  # Add your OpenAI API key

# 6. Run with Gunicorn
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:8000 main:app
```

#### Option 2: Heroku
```bash
# 1. Install Heroku CLI
# 2. Login to Heroku
heroku login

# 3. Create app
heroku create your-app-name

# 4. Add buildpacks
heroku buildpacks:add heroku/python
heroku buildpacks:add https://github.com/heroku-community/apt-buildpack.git

# 5. Create Aptfile for system dependencies
echo "tesseract-ocr" > Aptfile

# 6. Set environment variables
heroku config:set OPENAI_API_KEY=your_key

# 7. Deploy
git push heroku main
```

#### Option 3: Docker
```bash
# Create backend/Dockerfile
FROM python:3.11-slim

RUN apt-get update && apt-get install -y tesseract-ocr
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt && python -m spacy download en_core_web_sm
COPY . .
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```bash
# Build and run
docker build -t medical-bill-analyzer .
docker run -p 8000:8000 -e OPENAI_API_KEY=your_key medical-bill-analyzer
```

### Deploy Frontend (to Production)

#### Option 1: Vercel (Recommended for Next.js)
```bash
# 1. Install Vercel CLI
npm i -g vercel

# 2. Deploy
cd frontend
vercel

# 3. Set environment variables in Vercel dashboard
# NEXT_PUBLIC_API_URL=https://your-backend-url.com
```

#### Option 2: Netlify
```bash
# 1. Build the Next.js app
cd frontend
npm run build

# 2. Deploy the .next folder to Netlify
# Or use Netlify CLI:
npx netlify-cli deploy --prod
```

#### Option 3: Traditional Hosting
```bash
# 1. Build for production
cd frontend
npm run build

# 2. Copy .next folder to your server
# 3. Install Node.js and dependencies on server
# 4. Run production server
npm run start
```

---

## Environment Variables

### Backend (.env)
```
OPENAI_API_KEY=sk-your-api-key  # Optional: for enhanced AI classification
```

### Frontend (.env.local)
```
NEXT_PUBLIC_API_URL=http://localhost:8000  # Change in production
```

---

## Troubleshooting

### Tesseract Not Found
**Error**: "Tesseract OCR engine not found"

**Solution**:
- Windows: Download installer from https://github.com/UB-Mannheim/tesseract/wiki
- Mac: `brew install tesseract`
- Linux: `sudo apt-get install tesseract-ocr`
- Then update path in backend/services/ocr.py if needed

### CORS Errors
**Error**: "Access to XMLHttpRequest blocked by CORS policy"

**Solution**: The backend already has CORS enabled for localhost:3000. For production, update:
```python
# In main.py
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-frontend-domain.com"],
    ...
)
```

### OpenAI API Errors
**Error**: "OpenAI API key not found"

**Solution**: This is optional. The system falls back to spaCy + keyword matching. To enable:
1. Get API key from https://platform.openai.com/api-keys
2. Add to .env file: `OPENAI_API_KEY=sk-...`
3. Restart backend

### Bill Upload Fails
**Error**: "File is empty" or "Bill file is required"

**Solution**:
1. Ensure file is valid PDF/JPG/PNG
2. Check file size (max 50MB)
3. Try a different file format

---

## Next Steps

### Features to Add:
1. **User Authentication**: Save analysis history per user
2. **Database**: Store bills and analysis results
3. **Email Reports**: Send analysis reports via email
4. **Mobile App**: React Native version
5. **API Rate Limiting**: Prevent abuse
6. **Admin Dashboard**: Monitor usage and errors
7. **Multiple Languages**: Support Hindi, Tamil, etc.
8. **Real Insurance APIs**: Connect to actual insurance provider APIs for real-time rates

### Improvements:
1. Add more insurance plans and rules
2. Better OCR preprocessing for low-quality bills
3. Machine learning model for bill fraud detection
4. Export analysis as PDF/Excel
5. Bulk bill analysis
6. Insurance plan comparison tool (standalone)

---

## Support & License

For issues or questions, check:
- Backend logs: `backend/main.py` outputs to console
- Frontend console: Browser DevTools (F12)
- Common issues: See Troubleshooting section above

---

## Security Notes

1. **Never commit .env files** - Always use .env.example
2. **Validate file uploads** - Only accept PDF/JPG/PNG
3. **Sanitize OCR output** - The system filters special characters
4. **Rate limiting** - Add in production
5. **HTTPS only** - Use HTTPS in production
6. **API authentication** - Consider adding JWT/API keys for production

---

Last Updated: 2026
