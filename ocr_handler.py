"""
OCR Handler Module
Handles OCR-based extraction from scanned PDFs using pytesseract
"""

import pytesseract
from pdf2image import convert_from_path
from PIL import Image
import logging
import os
from typing import Dict, List, Optional, Any
import tempfile

logger = logging.getLogger(__name__)


class OCRHandler:
    """Handles OCR extraction from scanned PDFs."""
    
    def __init__(self, tesseract_cmd: Optional[str] = None, dpi: int = 300):
        """
        Initialize OCR handler.
        
        Args:
            tesseract_cmd: Path to tesseract executable (if not in PATH)
            dpi: DPI for PDF to image conversion (higher = better quality, slower)
        """
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
        self.dpi = dpi
        self._check_tesseract()
    
    def _check_tesseract(self):
        """Check if tesseract is available."""
        try:
            pytesseract.get_tesseract_version()
        except Exception as e:
            logger.warning(f"Tesseract may not be installed: {str(e)}")
            logger.warning("Please install Tesseract OCR: https://github.com/tesseract-ocr/tesseract")
    
    def pdf_to_images(self, pdf_path: str) -> List[Image.Image]:
        """
        Convert PDF pages to images.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            List of PIL Image objects
        """
        try:
            images = convert_from_path(pdf_path, dpi=self.dpi)
            return images
        except Exception as e:
            logger.error(f"Error converting PDF to images: {str(e)}")
            raise
    
    def extract_text_from_image(self, image: Image.Image, lang: str = 'eng') -> str:
        """
        Extract text from a single image using OCR.
        
        Args:
            image: PIL Image object
            lang: Language code for OCR (e.g., 'eng', 'eng+fra')
            
        Returns:
            Extracted text
        """
        try:
            # Preprocess image for better OCR results
            # Convert to grayscale if needed
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Use pytesseract to extract text
            text = pytesseract.image_to_string(image, lang=lang)
            return text
        except Exception as e:
            logger.error(f"Error extracting text from image: {str(e)}")
            return ""
    
    def extract_text_from_pdf(self, pdf_path: str, lang: str = 'eng') -> str:
        """
        Extract text from scanned PDF using OCR.
        
        Args:
            pdf_path: Path to the PDF file
            lang: Language code for OCR
            
        Returns:
            Combined text from all pages
        """
        images = self.pdf_to_images(pdf_path)
        all_text = []
        
        for i, image in enumerate(images):
            logger.info(f"Processing page {i + 1}/{len(images)} with OCR...")
            page_text = self.extract_text_from_image(image, lang=lang)
            all_text.append(page_text)
        
        return "\n".join(all_text)
    
    def extract_tables_from_image(self, image: Image.Image, lang: str = 'eng') -> List[List[List[str]]]:
        """
        Extract tables from image using OCR.
        
        Args:
            image: PIL Image object
            lang: Language code for OCR
            
        Returns:
            List of tables (list of rows, each row is list of cells)
        """
        try:
            # Use pytesseract to get structured data
            data = pytesseract.image_to_data(image, lang=lang, output_type=pytesseract.Output.DICT)
            
            # This is a simplified table extraction
            # For more complex tables, consider using table detection libraries
            # or custom logic based on bounding boxes
            
            # Group words by line
            lines = {}
            for i, word in enumerate(data['text']):
                if word.strip():
                    line_num = data['line_num'][i]
                    if line_num not in lines:
                        lines[line_num] = []
                    lines[line_num].append(word)
            
            # Convert to table format
            table = [lines[key] for key in sorted(lines.keys())]
            return [table] if table else []
        except Exception as e:
            logger.error(f"Error extracting tables from image: {str(e)}")
            return []
    
    def extract_structured_data(self, pdf_path: str, lang: str = 'eng') -> Dict[str, Any]:
        """
        Extract structured data from scanned PDF using OCR.
        
        Args:
            pdf_path: Path to the PDF file
            lang: Language code for OCR
            
        Returns:
            Dictionary containing extracted text and tables
        """
        images = self.pdf_to_images(pdf_path)
        all_text = []
        all_tables = []
        
        for i, image in enumerate(images):
            logger.info(f"Processing page {i + 1}/{len(images)} with OCR...")
            page_text = self.extract_text_from_image(image, lang=lang)
            all_text.append(page_text)
            
            # Extract tables from this page
            page_tables = self.extract_tables_from_image(image, lang=lang)
            all_tables.extend(page_tables)
        
        return {
            "text": "\n".join(all_text),
            "tables": all_tables,
            "metadata": {
                "num_pages": len(images),
                "extraction_method": "OCR"
            }
        }


