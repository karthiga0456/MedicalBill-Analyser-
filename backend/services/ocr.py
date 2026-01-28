import logging
import os
from PIL import Image

logger = logging.getLogger(__name__)

# Try to import EasyOCR
try:
    import easyocr
    EASYOCR_AVAILABLE = True
    # Initialize reader once (expensive operation)
    reader = None
except ImportError:
    EASYOCR_AVAILABLE = False
    reader = None


def _get_reader():
    """Lazy load EasyOCR reader on first use."""
    global reader
    if reader is None and EASYOCR_AVAILABLE:
        logger.info("Initializing EasyOCR reader (first run, may take 30 seconds)...")
        reader = easyocr.Reader(['en'], gpu=False)
        logger.info("EasyOCR reader ready")
    return reader


def extract_text(image_path: str) -> str:
    """
    Extract text from medical bill image using EasyOCR.
    Supports PDF, PNG, JPG, and other common image formats.
    
    Args:
        image_path: Path to the image file
        
    Returns:
        Extracted text as string. Returns empty string if extraction fails.
    """
    try:
        if not os.path.exists(image_path):
            logger.error(f"Image file not found: {image_path}")
            return ""

        if not EASYOCR_AVAILABLE:
            logger.error(
                "EasyOCR not installed. "
                "Install with: pip install easyocr"
            )
            return ""

        logger.info(f"Starting OCR extraction for: {image_path}")
        
        # Open and verify image
        try:
            image = Image.open(image_path)
            logger.info(f"Image loaded. Size: {image.size}, Mode: {image.mode}")
        except Exception as e:
            logger.error(f"Failed to open image: {e}")
            return ""
        
        # Get EasyOCR reader
        ocr_reader = _get_reader()
        if ocr_reader is None:
            logger.error("Failed to initialize OCR reader")
            return ""
        
        # Extract text using EasyOCR
        logger.info("Running OCR extraction...")
        results = ocr_reader.readtext(image_path)
        
        if not results:
            logger.warning(f"OCR extraction returned no results for {image_path}")
            return ""
        
        # Combine all text from results
        # Results format: [(text, confidence), ...]
        extracted_lines = []
        for detection in results:
            text = detection[1]  # Text is at index 1
            confidence = detection[2]  # Confidence score
            
            if confidence > 0.1:  # Only include reasonably confident detections
                extracted_lines.append(text)
        
        text = "\n".join(extracted_lines)
        
        if not text or not text.strip():
            logger.warning(f"OCR extraction returned empty text for {image_path}")
            return ""
        
        logger.info(f"OCR extraction successful. Extracted {len(text)} characters from {len(results)} detections")
        return text

    except FileNotFoundError as e:
        logger.error(f"File not found during OCR: {e}")
        return ""
    except IOError as e:
        logger.error(f"IO error during image processing: {e}")
        return ""
    except Exception as e:
        logger.error(f"Unexpected error during OCR extraction: {e}", exc_info=True)
        return ""
