import io
import logging
from PIL import Image

logger = logging.getLogger(__name__)

_easyocr_reader = None


def get_ocr_reader():
    global _easyocr_reader
    if _easyocr_reader is None:
        try:
            import easyocr
            logger.info("Initializing EasyOCR reader (English)...")
            _easyocr_reader = easyocr.Reader(['en'], gpu=False)
        except Exception as e:
            logger.warning(f"EasyOCR initialization deferred/failed: {e}")
            _easyocr_reader = False
    return _easyocr_reader


class OCREngine:
    """OCR engine extracting visible text from screenshot bytes."""

    def extract_text(self, image_bytes: bytes) -> str:
        if not image_bytes:
            return ""

        reader = get_ocr_reader()
        if not reader:
            return ""

        try:
            # Perform OCR on image bytes
            results = reader.readtext(image_bytes)
            extracted_words = []
            for bbox, text, prob in results:
                if prob >= 0.35:
                    extracted_words.append(text)

            ocr_snippet = " ".join(extracted_words)
            return ocr_snippet[:1000]  # Cap at 1000 chars for performance
        except Exception as e:
            logger.error(f"Error during OCR extraction: {e}")
            return ""


ocr_engine = OCREngine()
