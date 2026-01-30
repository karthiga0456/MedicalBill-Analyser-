import logging
import os
from PIL import Image

logger = logging.getLogger(__name__)

# Try to import OCR libraries
try:
    import easyocr
    EASYOCR_AVAILABLE = True
    reader = None
except ImportError:
    EASYOCR_AVAILABLE = False
    reader = None

try:
    import pytesseract
    PYTESSERACT_AVAILABLE = True
    # Set tesseract path for Windows
    pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
except ImportError:
    PYTESSERACT_AVAILABLE = False


def _get_reader():
    """Lazy load EasyOCR reader on first use."""
    global reader
    if reader is None and EASYOCR_AVAILABLE:
        try:
            logger.info("Initializing EasyOCR reader (may take ~30s on first run)...")
            reader = easyocr.Reader(['en'], gpu=False)
            logger.info("EasyOCR reader initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize EasyOCR reader: {e}")
            reader = None
    return reader


def extract_text(image_path: str) -> str:
    """
    Extract text from medical bill image using pytesseract (primary) and EasyOCR (fallback).
    Supports PNG, JPG, JPEG.
    """
    try:
        if not os.path.exists(image_path):
            logger.error(f"Image file not found: {image_path}")
            return ""

        logger.info(f"Starting OCR for: {image_path}")

        # Verify image
        try:
            image = Image.open(image_path)
            logger.info(f"Image loaded: {image.size}, mode={image.mode}")
            # Convert to RGB if needed
            if image.mode not in ('RGB', 'L'):
                image = image.convert('RGB')
                logger.info("Converted image to RGB")
        except Exception as e:
            logger.error(f"Failed to open image: {e}")
            return ""

        extracted_text = ""

        # Try pytesseract first
        if PYTESSERACT_AVAILABLE:
            try:
                logger.info("Attempting OCR with pytesseract...")
                extracted_text = pytesseract.image_to_string(image)
                if extracted_text.strip():
                    logger.info(f"pytesseract success: {len(extracted_text)} chars")
                    logger.debug(f"Sample text: {extracted_text[:200]}")
                    return extracted_text
                else:
                    logger.warning("pytesseract returned empty text")
            except Exception as e:
                logger.error(f"pytesseract failed: {e}")

        # Fallback to EasyOCR
        if EASYOCR_AVAILABLE and not extracted_text.strip():
            try:
                logger.info("Falling back to EasyOCR...")
                ocr_reader = _get_reader()
                if ocr_reader is None:
                    logger.error("OCR reader initialization failed")
                    return ""

                results = ocr_reader.readtext(image, detail=1)

                if not results:
                    logger.warning("EasyOCR returned no results")
                    return ""

                extracted_lines = []
                for bbox, text, confidence in results:
                    logger.debug(f"EasyOCR detection: '{text}' (confidence: {confidence:.3f})")
                    if confidence > 0.05:  # Lower threshold
                        extracted_lines.append(text)

                extracted_text = "\n".join(extracted_lines)

                if extracted_text.strip():
                    logger.info(f"EasyOCR success: {len(extracted_text)} chars from {len(results)} detections")
                    logger.debug(f"Sample text: {extracted_text[:200]}")
                    return extracted_text
                else:
                    logger.warning("EasyOCR output empty after filtering")

            except Exception as e:
                logger.error(f"EasyOCR failed: {e}")

        if not extracted_text.strip():
            logger.error("All OCR methods failed to extract text")
            return ""

        return extracted_text

    except Exception as e:
        logger.error("Unexpected OCR error", exc_info=True)
        return ""
