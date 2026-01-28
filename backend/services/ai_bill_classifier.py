import spacy
import openai
import os
import json
import logging
from typing import Optional

logger = logging.getLogger(__name__)

# Load OpenAI API key from environment
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")

try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Warning: spaCy model en_core_web_sm not found. Install with: python -m spacy download en_core_web_sm")
    nlp = None

CATEGORY_KEYWORDS = {
    "room": ["room", "icu", "ward", "bed", "accommodation", "ac", "non-ac", "nursing", "ward rent"],
    "doctor": ["doctor", "consultation", "surgeon", "physician", "consultant", "specialist", "fee", "visit"],
    "medicine": ["tablet", "injection", "drug", "medicine", "pharma", "medication", "syrup", "capsule"],
    "lab": ["test", "lab", "laboratory", "scan", "x-ray", "xray", "ultrasound", "mri", "ct", "pathology"],
    "procedure": ["procedure", "surgery", "operation", "operative", "anesthesia", "anaesthesia"],
    "diagnostic": ["diagnostic", "imaging", "radiology", "ecg", "ekg"],
    "implant": ["implant", "stent", "pacemaker", "prosthetic"],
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
        prompt = f"""Classify this medical bill line item into one of these categories: 
        room, doctor, medicine, lab, procedure, diagnostic, implant, or other.
        
        Line: "{line}"
        
        Respond with JSON: {{"category": "category_name", "confidence": 0.0-1.0, "explanation": "brief reason"}}"""

        response = openai.ChatCompletion.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=100,
            temperature=0.3,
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
    if not line or not line.strip():
        return "other"

    line_lower = line.lower()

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
        for category, keywords in CATEGORY_KEYWORDS.items():
            if any(kw in line_lower for kw in keywords):
                return category

    return "other"


def classify_line(line: str) -> str:
    """Classify medical bill line (main entry point). Returns category string."""
    result = classify_line_with_ai(line)
    return result.get("category", "other")

