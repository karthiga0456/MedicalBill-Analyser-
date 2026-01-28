# System Architecture & Components

## 🏗️ High-Level Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                     END USER (Browser)                          │
└────────────────────────────────────────────────────────────────┘
                              ↕
                         HTTPS/HTTP
                              ↕
┌────────────────────────────────────────────────────────────────┐
│                   FRONTEND (Next.js)                            │
│            Running on: http://localhost:3000                    │
├────────────────────────────────────────────────────────────────┤
│  • home page.tsx          → Bill upload UI                     │
│  • analysis/page.tsx      → Results & recommendations          │
│  • UI Components          → Shadcn/ui library                 │
│  • API Client             → Fetch to FastAPI backend           │
└────────────────────────────────────────────────────────────────┘
                              ↕
                     REST API (JSON)
                              ↕
┌────────────────────────────────────────────────────────────────┐
│                   BACKEND (FastAPI)                             │
│            Running on: http://localhost:8000                    │
├────────────────────────────────────────────────────────────────┤
│  main.py - API Router                                          │
│  ├─ POST /analyze                                              │
│  ├─ POST /compare-plans                                        │
│  ├─ GET /available-plans                                       │
│  └─ GET /health                                                │
│                                                                 │
│  Processing Pipeline:                                          │
│  ┌──────────────────────────────────────────────┐             │
│  │ 1. OCR (Tesseract)                           │             │
│  │    File → Text extraction                    │             │
│  │    ├─ Input: PDF, JPG, PNG                  │             │
│  │    ├─ Process: Image to text                │             │
│  │    └─ Output: Raw text                       │             │
│  └──────────────────────────────────────────────┘             │
│                      ↓                                          │
│  ┌──────────────────────────────────────────────┐             │
│  │ 2. Bill Parser (bill_parser.py)              │             │
│  │    Text → Structured charges                 │             │
│  │    ├─ Extract amounts                        │             │
│  │    ├─ Identify line items                    │             │
│  │    └─ Parse into charge objects              │             │
│  └──────────────────────────────────────────────┘             │
│                      ↓                                          │
│  ┌──────────────────────────────────────────────┐             │
│  │ 3. AI Classifier (ai_bill_classifier.py)    │             │
│  │    Charges → Categorized charges             │             │
│  │    ├─ spaCy NLP (always)                    │             │
│  │    ├─ OpenAI API (optional, if key exists)  │             │
│  │    └─ Category: room|doctor|medicine|...    │             │
│  └──────────────────────────────────────────────┘             │
│                      ↓                                          │
│  ┌──────────────────────────────────────────────┐             │
│  │ 4. Insurance Rules (insurance_rules.py)     │             │
│  │    Charges → Coverage calculation            │             │
│  │    ├─ Apply plan-specific rules              │             │
│  │    ├─ Calculate covered amount               │             │
│  │    ├─ Calculate non-covered amount           │             │
│  │    └─ Identify billing errors                │             │
│  └──────────────────────────────────────────────┘             │
│                      ↓                                          │
│  ┌──────────────────────────────────────────────┐             │
│  │ 5. Comparison Engine (insurance_comparison.py)│             │
│  │    Single plan → Top 5 alternatives          │             │
│  │    ├─ Analyze all 6 plans                   │             │
│  │    ├─ Calculate coverage for each           │             │
│  │    ├─ Estimate annual savings               │             │
│  │    └─ Rank by value                         │             │
│  └──────────────────────────────────────────────┘             │
│                      ↓                                          │
│  ┌──────────────────────────────────────────────┐             │
│  │ 6. Response Builder                          │             │
│  │    Output JSON:                              │             │
│  │    ├─ Analysis data                         │             │
│  │    ├─ Alternative plans                     │             │
│  │    ├─ Billing errors                        │             │
│  │    └─ Detailed breakdown                    │             │
│  └──────────────────────────────────────────────┘             │
└────────────────────────────────────────────────────────────────┘
                              ↕
                    File System (Uploads)
                    Temporary storage
                    Cleaned up after processing
```

---

## 📦 Component Details

### Backend Services

#### 1. **ocr.py** - Optical Character Recognition
```python
extract_text(image_path: str) → str

Input:  PDF/JPG/PNG file path
Process: Tesseract-OCR engine
Output: Raw extracted text
```

**Key Features:**
- Auto-detects Tesseract installation
- Handles multiple image formats
- Error logging and fallbacks
- Temporary file cleanup

**Example Flow:**
```
Hospital_Bill.pdf 
    ↓ (Tesseract)
"Room Rent: 5000
 Doctor Fee: 1500
 Medicine: 2345
 ..."
```

---

#### 2. **bill_parser.py** - Bill Parsing
```python
parse_bill(text: str) → Tuple[List[Item], float]

Input:  Raw extracted text
Process: Line-by-line parsing
Output: (items list, total amount)
```

**Processing:**
1. Split text into lines
2. Extract monetary amounts using regex
3. Classify each line
4. Sum total amount

**Example Output:**
```python
items = [
  {
    "description": "Room Rent (2 days)",
    "category": "room",
    "amount": 10000
  },
  {
    "description": "Doctor Consultation",
    "category": "doctor",
    "amount": 1500
  },
  ...
]
total = 96045
```

---

#### 3. **ai_bill_classifier.py** - AI Classification
```python
classify_line_with_ai(line: str) → Dict

Input:  Single charge line
Process: NLP + OpenAI API (optional)
Output: {category, confidence, explanation}
```

**Classification Categories:**
- `room` - Hospital room, bed, accommodation
- `doctor` - Doctor fees, consultation
- `medicine` - Medicines, drugs, injections
- `lab` - Lab tests, pathology
- `procedure` - Surgery, operation
- `diagnostic` - Imaging, X-ray, ultrasound
- `implant` - Surgical implants, stents
- `other` - Unclassified

**Fallback Chain:**
1. Try OpenAI API (if key configured)
2. Fall back to spaCy NLP + keywords
3. Fall back to keyword matching only

---

#### 4. **insurance_rules.py** - Coverage Rules
```python
apply_rules(items: List[Dict], plan_id: str) 
  → Tuple[float, float, List[str]]

Input:  Items list, insurance plan ID
Process: Apply coverage rules
Output: (covered_amount, non_covered_amount, errors)
```

**Rules by Category:**
- **Room**: Daily limit per plan (₹5K-₹8K)
- **Medicine**: Check if plan covers
- **Doctor/Lab**: Usually fully covered
- **Procedure**: Usually fully covered
- **Implant**: 50% coverage typically
- **Other**: Not covered

**Example:**
```
Bill Item: Room ₹5000/day × 2 = ₹10,000
Plan Limit: ₹5,000/day
Coverage: ₹5,000 × 2 = ₹10,000 ✅

Bill Item: Implant ₹30,000
Coverage: ₹30,000 × 0.5 = ₹15,000
Non-covered: ₹15,000
```

---

#### 5. **insurance_comparison.py** - Plan Comparison (NEW)
```python
find_best_alternatives(items: List[Dict], current_plan: str)
  → List[Dict]

Input:  Parsed items, current plan ID
Process: Analyze all 6 plans
Output: Top 5 alternatives with details
```

**Analysis Per Plan:**
1. Calculate coverage for each item
2. Sum total covered amount
3. Calculate out-of-pocket
4. Estimate annual savings
5. Rank by value

**Insurance Plan Database:**
```python
INSURANCE_PLANS = {
  "star-health": {
    "name": "Star Health Insurance",
    "room_limit": 5000,
    "medicine_coverage": True,
    "annual_limit": 500000,
    "premium": 12000,
  },
  # ... 5 more plans
}
```

---

### Frontend Components

#### 1. **page.tsx** (Home/Upload)
```tsx
Components:
├─ Card                 (Main container)
├─ Select              (Insurance plan selector)
├─ FileInput (Bill)    (Bill upload)
├─ FileInput (Summary) (Optional summary)
├─ Preview            (Bill preview)
└─ Button             (Analyze button)

State Management:
├─ selectedPlan
├─ billFile
├─ summaryFile
├─ isLoading
└─ billPreviewUrl

Flow:
1. User selects insurance plan
2. User uploads bill
3. Optional: Upload visit summary
4. Click "Analyze"
5. Store payload in sessionStorage
6. Navigate to /analysis
```

---

#### 2. **analysis/page.tsx** (Results)
```tsx
Components:
├─ Header             (Title + back button)
├─ SummaryCards       (Financial summary)
├─ KeyFindings        (Errors + explanations)
├─ ItemizedTable      (Charge breakdown)
├─ Recommendations    (Alternative plans) ← NEW
└─ ActionButtons      (Analyze another, Download)

State Management:
├─ loading
├─ error
├─ result             (API response)
├─ payload            (User input)
├─ explanations       (Generated)
└─ summaryMessage     (Generated)

Flow:
1. Component mounts
2. Fetch payload from sessionStorage
3. Convert data URLs to Files
4. POST to /analyze endpoint
5. Wait for response (5-30 seconds)
6. Display results
7. Show recommendations
```

---

## 🔄 Data Flow Example

```
USER UPLOADS BILL
       ↓
Frontend: page.tsx
  ├─ User selects plan: "star-health"
  ├─ User uploads bill.pdf
  └─ Click "Analyze"
       ↓
SessionStorage stores:
  {
    insurance_plan: "star-health",
    bill: { name, type, dataUrl },
    summary: { name, type, dataUrl }  // optional
  }
       ↓
Navigate to /analysis
       ↓
Frontend: analysis/page.tsx
  ├─ Fetch payload from sessionStorage
  ├─ Convert dataUrl → File
  └─ POST to /analyze
       ↓
Backend: main.py
  ├─ Validate inputs
  ├─ Save bill to disk
  └─ Call analyze_bill()
       ↓
Backend Pipeline:
  1. extract_text()
     bill.pdf → "Room Rent: 5000\nDoctor: 1500\n..."
     
  2. parse_bill()
     → [
         {description: "Room Rent", amount: 5000},
         {description: "Doctor", amount: 1500}
       ]
     total: 6500
     
  3. classify_line()
     "Room Rent" → category: "room"
     "Doctor" → category: "doctor"
     → Updated items with categories
     
  4. apply_rules()
     items + "star-health"
     → covered: 6500, non_covered: 0
     
  5. find_best_alternatives()
     items + "star-health"
     → [
         {plan: "hdfc-ergo", savings: 2000},
         {plan: "ayushman-bharat", savings: 8000},
         ...
       ]
       
  6. Build response
     {
       insurance_plan: "star-health",
       total_bill_amount: 6500,
       covered_amount: 6500,
       you_pay: 0,
       items: [...],
       alternative_plans: [...]
     }
       ↓
Backend: Return JSON
       ↓
Frontend: Display Results
  ├─ Show financial summary
  ├─ Show itemized charges
  ├─ Show alternative plans
  └─ Recommendations
```

---

## 📡 API Response Structure

### /analyze Endpoint Response
```json
{
  "insurance_plan": "star-health",
  "total_bill_amount": 96045,
  "covered_amount": 75000,
  "non_covered_amount": 21045,
  "you_pay": 21045,
  "billing_errors": [
    "Room rent exceeds daily limit",
    "Implants partially covered (50%)"
  ],
  "items": [
    {
      "description": "Room Rent (3 days @ ₹5000/day)",
      "category": "room",
      "amount": 15000
    },
    ...
  ],
  "alternative_plans": [
    {
      "plan_id": "hdfc-ergo",
      "plan_name": "HDFC ERGO Health Insurance",
      "your_out_of_pocket": 15000,
      "coverage_improvement": 6000,
      "annual_premium": 15000,
      "estimated_annual_savings": 9000,
      "recommendation": "Highly Recommended"
    },
    ...
  ],
  "raw_text_snippet": "Room Rent (3 days @ ₹5000..."
}
```

---

## ⚡ Performance Characteristics

### Processing Times (Per Bill)
- OCR Extraction: 5-15 seconds
- Bill Parsing: 1-2 seconds
- AI Classification: 2-5 seconds
- Insurance Calculation: <1 second
- Comparison Analysis: <2 seconds
- **Total: 10-30 seconds**

### Memory Usage
- Idle: ~200MB
- During processing: ~500MB
- Peak (large PDF): ~1GB

### Storage
- Temporary uploads: Deleted after processing
- No persistent storage (optional: add database)

---

## 🔐 Security Architecture

```
┌─────────────────┐
│   User Input    │
│   (Frontend)    │
└────────┬────────┘
         │
    VALIDATION
    ├─ File type check (PDF/JPG/PNG)
    ├─ File size check (<50MB)
    └─ Format validation
         │
┌────────▼─────────────────────┐
│   Safe to Process (Backend)   │
└────────┬─────────────────────┘
         │
    PROCESSING
    ├─ Temporary file storage
    ├─ No database storage
    ├─ No logging of content
    └─ Automatic cleanup
         │
┌────────▼──────────────┐
│   Results to User     │
│   (Frontend Display)  │
└─────────────────────┘
```

---

## 🚀 Deployment Architecture

### Development
```
Localhost
├─ Backend: :8000
├─ Frontend: :3000
└─ Files: ./uploads/
```

### Production (Example)
```
AWS/Heroku/Docker
├─ Backend API: api.yourdomain.com:443 (HTTPS)
├─ Frontend: yourdomain.com (CDN)
└─ Database: PostgreSQL (optional)
    └─ RDS or managed DB
```

---

## 🔧 Extension Points

Where to add features:

1. **New Insurance Plans**
   - Edit: `backend/services/insurance_comparison.py`
   - Add plan to `INSURANCE_PLANS` dict

2. **New Charge Categories**
   - Edit: `backend/services/ai_bill_classifier.py`
   - Add to `CATEGORY_KEYWORDS` dict

3. **Custom Rules**
   - Edit: `backend/services/insurance_rules.py`
   - Modify `apply_rules()` function

4. **New API Endpoints**
   - Edit: `backend/main.py`
   - Add new `@app.post()` or `@app.get()` decorator

5. **UI Changes**
   - Frontend components in: `frontend/components/ui/`
   - Pages in: `frontend/app/`

---

## 📊 Database Schema (When Added)

```sql
CREATE TABLE users (
  id UUID PRIMARY KEY,
  email VARCHAR UNIQUE,
  password_hash VARCHAR,
  created_at TIMESTAMP
);

CREATE TABLE bill_analyses (
  id UUID PRIMARY KEY,
  user_id UUID REFERENCES users(id),
  bill_filename VARCHAR,
  total_amount DECIMAL,
  covered_amount DECIMAL,
  your_pay DECIMAL,
  insurance_plan VARCHAR,
  analysis_json JSONB,
  created_at TIMESTAMP
);

CREATE TABLE recommendations (
  id UUID PRIMARY KEY,
  analysis_id UUID REFERENCES bill_analyses(id),
  alternative_plan VARCHAR,
  savings_amount DECIMAL,
  clicked BOOLEAN,
  created_at TIMESTAMP
);
```

---

## 🎯 Next Architecture Changes

As application scales:

1. **Add Message Queue** (Celery)
   - Long-running OCR → Background job
   - Webhook notifications to frontend

2. **Add Caching** (Redis)
   - Cache insurance plan data
   - Cache popular bills analysis

3. **Add Database** (PostgreSQL)
   - Store user data
   - Store analysis history
   - Track recommendations

4. **Add Monitoring** (Sentry, Datadog)
   - Error tracking
   - Performance monitoring
   - Usage analytics

5. **Add Load Balancer** (Nginx)
   - Multiple backend instances
   - Auto-scaling

---

This architecture is designed to be:
- ✅ **Scalable** - Can grow to handle thousands of users
- ✅ **Maintainable** - Clear separation of concerns
- ✅ **Extensible** - Easy to add new features
- ✅ **Reliable** - Error handling and fallbacks
- ✅ **Secure** - Input validation and data protection
