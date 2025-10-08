"""
PDF Extractor Module
Handles extraction of text and tabular data from PDF files using pdfplumber and pdfminer.six
"""

import pdfplumber
from pdfminer.high_level import extract_text as pdfminer_extract
from pdfminer.layout import LAParams
import logging
from typing import Dict, List, Optional, Any
import re

logger = logging.getLogger(__name__)


class PDFExtractor:
    """Extracts text and tabular data from PDF files."""
    
    def __init__(self, use_pdfplumber: bool = True):
        """
        Initialize PDF extractor.
        
        Args:
            use_pdfplumber: If True, use pdfplumber for extraction (better for tables).
                           If False, use pdfminer.six (better for complex layouts).
        """
        self.use_pdfplumber = use_pdfplumber
    
    def extract_text(self, pdf_path: str) -> str:
        """
        Extract all text from PDF.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Extracted text as a string
        """
        try:
            if self.use_pdfplumber:
                text = ""
                with pdfplumber.open(pdf_path) as pdf:
                    for page in pdf.pages:
                        page_text = page.extract_text()
                        if page_text:
                            text += page_text + "\n"
                return text
            else:
                laparams = LAParams(
                    line_margin=0.5,
                    word_margin=0.1,
                    char_margin=2.0,
                    boxes_flow=0.5
                )
                return pdfminer_extract(pdf_path, laparams=laparams)
        except Exception as e:
            logger.error(f"Error extracting text from {pdf_path}: {str(e)}")
            raise
    
    def extract_tables(self, pdf_path: str, page_number: Optional[int] = None) -> List[List[List[str]]]:
        """
        Extract tables from PDF.
        
        Args:
            pdf_path: Path to the PDF file
            page_number: Specific page number (None for all pages)
            
        Returns:
            List of tables, where each table is a list of rows (list of cells)
        """
        tables = []
        try:
            with pdfplumber.open(pdf_path) as pdf:
                pages = [pdf.pages[page_number]] if page_number is not None else pdf.pages
                
                for page in pages:
                    page_tables = page.extract_tables()
                    if page_tables:
                        tables.extend(page_tables)
        except Exception as e:
            logger.error(f"Error extracting tables from {pdf_path}: {str(e)}")
            raise
        
        return tables
    
    def extract_structured_data(self, pdf_path: str) -> Dict[str, Any]:
        """
        Extract structured data including text and tables.
        
        Args:
            pdf_path: Path to the PDF file
            
        Returns:
            Dictionary containing extracted text and tables
        """
        result = {
            "text": self.extract_text(pdf_path),
            "tables": self.extract_tables(pdf_path),
            "metadata": {}
        }
        
        # Extract metadata
        try:
            with pdfplumber.open(pdf_path) as pdf:
                result["metadata"] = {
                    "num_pages": len(pdf.pages),
                    "title": pdf.metadata.get("Title", ""),
                    "author": pdf.metadata.get("Author", ""),
                    "creation_date": str(pdf.metadata.get("CreationDate", ""))
                }
        except Exception as e:
            logger.warning(f"Could not extract metadata: {str(e)}")
        
        return result
    
    def find_field_value(self, text: str, field_pattern: str, case_sensitive: bool = False) -> Optional[str]:
        """
        Find a field value using regex pattern.
        
        Args:
            text: Text to search in
            field_pattern: Regex pattern to match the field
            case_sensitive: Whether search should be case sensitive
            
        Returns:
            Matched value or None
        """
        flags = 0 if case_sensitive else re.IGNORECASE
        match = re.search(field_pattern, text, flags)
        return match.group(1).strip() if match else None
    
    def is_scanned_pdf(self, pdf_path: str, threshold: float = 0.1) -> bool:
        """
        Determine if PDF is likely scanned (image-based).
        
        Args:
            pdf_path: Path to the PDF file
            threshold: Minimum text ratio to consider PDF as text-based
            
        Returns:
            True if PDF appears to be scanned, False otherwise
        """
        try:
            text = self.extract_text(pdf_path)
            # If extracted text is very short, likely scanned
            text_ratio = len(text.strip()) / 1000  # Normalize
            return text_ratio < threshold
        except:
            # If extraction fails, assume scanned
            return True



