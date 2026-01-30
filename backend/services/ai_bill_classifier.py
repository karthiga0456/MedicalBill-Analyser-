import os
import json
import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Load OpenAI API key from environment
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

# Lazy import for OpenAI
_openai = None

def _get_openai():
    """Lazy import of OpenAI to avoid startup issues."""
    global _openai
    if _openai is None:
        try:
            import openai
            _openai = openai
        except ImportError:
            _openai = None
    return _openai

try:
    import spacy
    SPACY_AVAILABLE = True
    nlp = None  # Load lazily
except ImportError:
    SPACY_AVAILABLE = False
    nlp = None

CATEGORY_KEYWORDS = {
    "room": ["room", "icu", "ward", "bed", "accommodation", "ac", "non-ac", "nursing", "ward rent", "stay", "admission", "hospitalization"],
    "doctor": ["doctor", "consultation", "surgeon", "physician", "consultant", "specialist", "fee", "visit", "cardiologist", "physician", "neurosurgeon", "orthopedic"],
    "medicine": ["tablet", "injection", "drug", "medicine", "pharma", "medication", "syrup", "capsule", "caps", "antibiotic", "painkiller", "insulin", "vaccine", "antihypertensive", "antiplatelet", "supplement"],
    "diagnostic": ["diagnostic", "imaging", "radiology", "ecg", "ekg", "echo", "echocardiography", "stress test", "treadmill", "holter", "scan", "x-ray", "xray", "ultrasound", "mri", "ct", "treadmill test"],
    "lab": ["lab", "laboratory", "pathology", "blood", "urine", "cbc", "troponin", "lipid", "liver function", "kidney function", "thyroid", "blood sugar", "glucose", "test"],
    "procedure": ["procedure", "surgery", "operation", "operative", "anesthesia", "anaesthesia", "catheterization", "angioplasty", "bypass", "laparoscopy"],
    "implant": ["implant", "stent", "pacemaker", "prosthetic", "valve", "joint", "knee", "hip", "shoulder"],
    "therapy": ["therapy", "physiotherapy", "rehab", "rehabilitation", "dialysis", "chemotherapy", "radiation", "oxygen", "ventilator"],
    "supplies": ["dressing", "bandage", "suture", "catheter", "tube", "iv", "fluid", "saline", "oxygen", "mask", "gloves"],
}

def classify_line_with_ai(line: str) -> dict:
    """
    Classify medical bill line using OpenAI API with fallback to spaCy.
    Returns dict with category, confidence, and explanation.
    """
    if not line or not line.strip():
        return {"category": "other", "confidence": 0.0, "explanation": "Empty line"}

    # If no OpenAI key, use spaCy fallback
    if not OPENAI_API_KEY:
        category = classify_line_spacy(line)
        return {"category": category, "confidence": 0.8, "explanation": "Classified using keyword matching"}

    try:
        openai = _get_openai()
        if not openai:
            raise ImportError("OpenAI not available")
            
        prompt = f"""Classify this medical bill line item into one of these categories: 
        room (accommodation, ward, bed charges), 
        doctor (consultation, specialist fees), 
        medicine (drugs, tablets, injections), 
        lab (tests, pathology, blood work), 
        procedure (surgery, operations, anesthesia), 
        diagnostic (scans, x-rays, imaging), 
        implant (stents, pacemakers, prosthetics), 
        therapy (physio, dialysis, chemo), 
        supplies (bandages, iv fluids, equipment), 
        or other.
        
        Line: "{line}"
        
        Consider the context and common medical billing terms. Be precise.
        
        Respond with JSON: {{"category": "category_name", "confidence": 0.0-1.0, "explanation": "brief reason"}}"""

        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=150,
            temperature=0.2,
        )

        result_text = response.choices[0].message.content.strip()
        result = json.loads(result_text)
        return result

    except Exception as e:
        logger.warning(f"OpenAI classification failed: {e}. Using spaCy fallback.")
        category = classify_line_spacy(line)
        return {"category": category, "confidence": 0.6, "explanation": "Classified using keyword matching (AI unavailable)"}


def classify_line_spacy(line: str) -> str:
    """Classify using spaCy and keywords (fallback method)."""
    global nlp
    line_lower = line.lower()
    
    if SPACY_AVAILABLE:
        # Load nlp model lazily
        if nlp is None:
            try:
                import spacy
                nlp = spacy.load("en_core_web_sm")
                logger.info("spaCy model loaded successfully")
            except OSError:
                logger.warning("spaCy model en_core_web_sm not found")
                nlp = None
        
        if nlp:
            doc = nlp(line_lower)
            for token in doc:
                for category, keywords in CATEGORY_KEYWORDS.items():
                    if token.text in keywords or token.lemma_ in keywords:
                        return category
            
            doc_text = " ".join([token.text for token in doc])
            for category, keywords in CATEGORY_KEYWORDS.items():
                if any(kw in doc_text for kw in keywords):
                    return category
    else:
        # Improved keyword matching: prioritize categories with more specific/long keywords
        # and count matches to choose the best category
        category_scores = {}
        
        for category, keywords in CATEGORY_KEYWORDS.items():
            score = 0
            for kw in keywords:
                if kw in line_lower:
                    # Give higher score for longer, more specific keywords
                    score += len(kw) * line_lower.count(kw)
            if score > 0:
                category_scores[category] = score
        
        if category_scores:
            # Return category with highest score
            best_category = max(category_scores, key=category_scores.get)
            return best_category

    return "other"


def classify_line(line: str) -> str:
    """Classify medical bill line (main entry point). Returns category string."""
    result = classify_line_with_ai(line)
    return result.get("category", "other")

