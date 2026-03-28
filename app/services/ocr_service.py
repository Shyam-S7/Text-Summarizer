import pytesseract
from PIL import Image
from io import BytesIO
from typing import Optional
import logging
import os
from config import TESSERACT_CMD

logger = logging.getLogger(__name__)

# Configure Tesseract path if it exists
if os.path.exists(TESSERACT_CMD):
    pytesseract.pytesseract.tesseract_cmd = TESSERACT_CMD


class OCRService:
    """Service for extracting text from images using OCR."""
    
    def extract_text(self, image_content: bytes) -> str:
        """
        Extract text from image using Tesseract OCR.
        
        Args:
            image_content: Image file content as bytes
            
        Returns:
            Extracted text from image
        """
        try:
            # Open image from bytes
            image = Image.open(BytesIO(image_content))
            logger.info(f"Processing image for OCR. Mode: {image.mode}")
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Perform OCR
            text = pytesseract.image_to_string(image)
            
            if not text or not text.strip():
                logger.warning("No text could be extracted from image.")
                raise ValueError("No text could be extracted from the image.")
            
            logger.info(f"OCR extracted {len(text)} characters.")
            return text.strip()
        
        except Exception as e:
            logger.error(f"OCR extraction failed: {str(e)}")
            raise ValueError(f"OCR extraction failed: {str(e)}")


# Singleton instance
_ocr_service_instance = None

def get_ocr_service() -> OCRService:
    """Get or create OCR service instance."""
    global _ocr_service_instance
    if _ocr_service_instance is None:
        _ocr_service_instance = OCRService()
    return _ocr_service_instance

