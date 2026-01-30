
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import shutil
import os
import logging
import asyncio
from pathlib import Path

from services.ocr import extract_text
from services.bill_parser import parse_bill
from services.insurance_rules import apply_rules
from services.insurance_comparison import find_best_alternatives, get_savings_breakdown, calculate_coverage_with_plan

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Medical Bill Analyzer API")

# Enable CORS for local frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000", "http://localhost:3000/", "*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path(__file__).parent / "uploads"
UPLOAD_DIR.mkdir(exist_ok=True)

# Map display names to plan keys
PLAN_NAME_TO_KEY = {
    "Star Health Insurance": "star-health",
    "HDFC ERGO Health Insurance": "hdfc-ergo", 
    "ICICI Lombard Health Insurance": "icici-lombard",
    "Government – Ayushman Bharat": "ayushman-bharat",
    "Employer Provided Health Insurance": "employer-provided",
    "No Insurance": "no-insurance"
}

# Request timeout (seconds) - AI processing may take time
REQUEST_TIMEOUT = 120  # 2 minutes for OCR + NLP processing


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "Medical Bill Analyzer API"}


@app.post("/analyze")
async def analyze_bill(
    insurance_plan: str = Form(...),
    bill: UploadFile = File(...),
    summary: UploadFile | None = File(None)
):
    """
    Analyze medical bill with OCR + AI classification.
    Returns detailed analysis with coverage breakdown and alternative plans.
    """
    bill_path = None
    try:
        # Validate inputs
        if not insurance_plan or not insurance_plan.strip():
            raise HTTPException(status_code=400, detail="Insurance plan is required")
        
        if not bill or not bill.filename:
            raise HTTPException(status_code=400, detail="Bill file is required")

        logger.info(f"Starting analysis for plan: {insurance_plan}, file: {bill.filename}")

        # Normalize insurance plan name to key
        insurance_plan_key = PLAN_NAME_TO_KEY.get(insurance_plan.strip(), insurance_plan.lower().replace(" ", "-"))
        logger.info(f"Normalized plan '{insurance_plan}' to key '{insurance_plan_key}'")

        # Save uploaded bill to temporary location
        bill_path = os.path.join(UPLOAD_DIR, bill.filename)
        try:
            content = await bill.read()
            if not content:
                raise HTTPException(status_code=400, detail="Uploaded file is empty")
            
            logger.info(f"Saving file {bill.filename}, size: {len(content)} bytes")
            with open(bill_path, "wb") as buffer:
                buffer.write(content)
            logger.info(f"Bill saved to {bill_path}")
        except Exception as e:
            logger.error(f"Failed to save bill file: {e}")
            raise HTTPException(status_code=500, detail="Failed to save uploaded file")

        # Run AI processing with timeout (OCR + NLP)
        try:
            # Check if file is text or image
            file_extension = os.path.splitext(bill.filename)[1].lower()
            is_text_file = file_extension in ['.txt', '.csv', '.md']
            
            if is_text_file:
                logger.info("Reading text file directly...")
                with open(bill_path, 'r', encoding='utf-8') as f:
                    extracted_text = f.read()
                logger.info(f"Text file read. Length: {len(extracted_text)}")
            else:
                logger.info("Starting OCR extraction (may take a few seconds)...")
                extracted_text = extract_text(bill_path)
                
                if not extracted_text or len(extracted_text.strip()) < 50:
                    logger.warning("OCR returned insufficient text, trying to read as text file...")
                    try:
                        with open(bill_path, 'r', encoding='utf-8') as f:
                            extracted_text = f.read()
                        if extracted_text and len(extracted_text.strip()) >= 50:
                            logger.info("Successfully read as text file")
                        else:
                            raise ValueError("Text file also empty")
                    except:
                        logger.warning("OCR returned insufficient text")
                        raise HTTPException(
                            status_code=400,
                            detail="Could not extract sufficient text from the bill image. Please ensure the image is clear and contains readable text, or upload a text file instead."
                        )
                
                logger.info(f"OCR completed. Text length: {len(extracted_text)}")
                logger.info(f"Sample extracted text: {extracted_text[:500]}...")
            
            logger.info("Starting AI bill parsing...")
            
            # Parse bill with AI classification
            items, total_amount = parse_bill(extracted_text)
            logger.info(f"Parsing completed. Items: {len(items)}, Total: {total_amount}")

            # Apply insurance rules for selected plan
            logger.info("Applying insurance rules...")
            covered, non_covered, errors = apply_rules(items, insurance_plan_key)
            logger.info(f"Rules applied. Covered: {covered}, Non-covered: {non_covered}, Errors: {len(errors)}")

            # Find better alternative plans
            logger.info("Finding alternative insurance plans...")
            alternatives = find_best_alternatives(items, insurance_plan_key)
            logger.info(f"Found {len(alternatives)} alternative plans")

        except asyncio.TimeoutError:
            logger.error("Analysis processing timed out")
            raise HTTPException(
                status_code=504,
                detail="Analysis processing took too long. Please try again with a smaller file."
            )
        except Exception as e:
            logger.error(f"Error during AI processing: {e}", exc_info=True)
            raise HTTPException(
                status_code=500,
                detail=f"Error during bill analysis: {str(e)}"
            )

        # Build response - only return real analyzed data
        you_pay = None
        if total_amount is not None and covered is not None:
            you_pay = total_amount - covered
            if you_pay < 0:
                you_pay = 0

        response = {
            "insurance_plan": insurance_plan,
            "total_bill_amount": total_amount,
            "covered_amount": covered if covered > 0 else 0,
            "non_covered_amount": non_covered if non_covered > 0 else 0,
            "you_pay": you_pay,
            "billing_errors": errors if errors else [],
            "items": items if items else [],
            "raw_text_snippet": (extracted_text[:1000] if extracted_text else ""),
            "alternative_plans": alternatives,
        }

        logger.info(f"Analysis completed successfully. Response: {len(response['items'])} items, {len(alternatives)} alternatives")
        return response

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Unexpected error in analyze_bill: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal server error during bill analysis")

    finally:
        # Cleanup: remove temporary bill file after processing
        if bill_path and os.path.exists(bill_path):
            try:
                os.remove(bill_path)
                logger.info(f"Cleaned up temp file: {bill_path}")
            except Exception as e:
                logger.warning(f"Failed to cleanup temp file {bill_path}: {e}")


@app.post("/compare-plans")
async def compare_plans(
    items: list,
    current_plan: str,
    alternative_plan: str
):
    """
    Compare two insurance plans for a given set of bill items.
    Returns detailed savings breakdown.
    """
    try:
        if not items or not isinstance(items, list):
            raise HTTPException(status_code=400, detail="Items list is required")
        
        if not current_plan or not alternative_plan:
            raise HTTPException(status_code=400, detail="Both plans are required")

        breakdown = get_savings_breakdown(items, current_plan, alternative_plan)
        return breakdown

    except Exception as e:
        logger.error(f"Error in compare_plans: {e}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Error comparing plans: {str(e)}")


@app.get("/available-plans")
async def get_available_plans():
    """Get all available insurance plans with basic details."""
    from services.insurance_comparison import INSURANCE_PLANS
    
    plans = []
    for plan_id, plan_info in INSURANCE_PLANS.items():
        plans.append({
            "id": plan_id,
            "name": plan_info.get("name"),
            "provider": plan_info.get("provider"),
            "room_limit": plan_info.get("room_limit"),
            "medicine_coverage": plan_info.get("medicine_coverage"),
            "annual_limit": plan_info.get("annual_limit"),
            "annual_premium": plan_info.get("premium", 0),
        })
    
    return {"plans": plans}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)