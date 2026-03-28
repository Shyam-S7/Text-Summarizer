import PyPDF2
import pdfplumber
from io import BytesIO
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class PDFProcessor:
    """Service for extracting text from PDF files."""
    
    def extract_text(self, file_content: bytes) -> str:
        """
        Extract text from PDF file content.
        
        Args:
            file_content: PDF file content as bytes
            
        Returns:
            Extracted text from PDF
        """
        text = ""
        logger.info("Starting PDF extraction...")
        
        # Try pdfplumber first (better for complex PDFs)
        try:
            with pdfplumber.open(BytesIO(file_content)) as pdf:
                pages_text = []
                for idx, page in enumerate(pdf.pages):
                    page_text = page.extract_text()
                    if page_text:
                        pages_text.append(page_text)
                text = "\n\n".join(pages_text)
                
                if text.strip():
                    logger.info(f"pdfplumber extracted {len(text)} characters from {len(pdf.pages)} pages.")
                    return text.strip()
        except Exception as e:
            logger.warning(f"pdfplumber extraction failed: {e}")
        
        # Fallback to PyPDF2
        try:
            logger.info("Falling back to PyPDF2 for extraction...")
            pdf_file = BytesIO(file_content)
            pdf_reader = PyPDF2.PdfReader(pdf_file)
            
            pages_text = []
            for page_num in range(len(pdf_reader.pages)):
                page = pdf_reader.pages[page_num]
                page_text = page.extract_text()
                if page_text:
                    pages_text.append(page_text)
            
            text = "\n\n".join(pages_text)
            
            if text.strip():
                logger.info(f"PyPDF2 extracted {len(text)} characters from {len(pdf_reader.pages)} pages.")
                return text.strip()
        except Exception as e:
            logger.error(f"PyPDF2 extraction failed: {e}")
        
        if not text.strip():
            logger.error("No text could be extracted from the PDF.")
            raise ValueError("Could not extract text from PDF. The PDF might be image-based or corrupted.")
        
        return text.strip()


# Singleton instance
_pdf_processor_instance = None

def get_pdf_processor() -> PDFProcessor:
    """Get or create PDF processor instance."""
    global _pdf_processor_instance
    if _pdf_processor_instance is None:
        _pdf_processor_instance = PDFProcessor()
    return _pdf_processor_instance

