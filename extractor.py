"""
Main Extractor Module
Orchestrates PDF extraction, OCR, FIBO mapping, and validation
"""

import logging
from typing import Dict, Optional, Any
from pathlib import Path

from .pdf_extractor import PDFExtractor
from .ocr_handler import OCRHandler
from .fibo_mapper import FIBOMapper
from .validator import DataValidator

logger = logging.getLogger(__name__)


class AppraisalPDFExtractor:
    """Main class for extracting and processing appraisal PDFs."""
    
    def __init__(self, tesseract_cmd: Optional[str] = None, ocr_dpi: int = 300):
        """
        Initialize the extractor.
        
        Args:
            tesseract_cmd: Path to tesseract executable (if not in PATH)
            ocr_dpi: DPI for OCR processing
        """
        self.pdf_extractor = PDFExtractor()
        self.ocr_handler = OCRHandler(tesseract_cmd=tesseract_cmd, dpi=ocr_dpi)
        self.fibo_mapper = FIBOMapper()
        self.validator = DataValidator()
    
    def extract(self, pdf_path: str, use_ocr: bool = None, 
               validate: bool = True, required_fields: list = None) -> Dict[str, Any]:
        """
        Extract and process appraisal PDF.
        
        Args:
            pdf_path: Path to the PDF file
            use_ocr: Force OCR usage (True), force text extraction (False), or auto-detect (None)
            validate: Whether to validate extracted data
            required_fields: List of required field names for validation
            
        Returns:
            Dictionary containing extracted data, FIBO mapping, and validation results
        """
        pdf_path = Path(pdf_path)
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF file not found: {pdf_path}")
        
        logger.info(f"Processing PDF: {pdf_path}")
        
        # Determine if OCR is needed
        if use_ocr is None:
            use_ocr = self.pdf_extractor.is_scanned_pdf(str(pdf_path))
            logger.info(f"Auto-detected PDF type: {'Scanned (OCR required)' if use_ocr else 'Text-based'}")
        else:
            logger.info(f"Using {'OCR' if use_ocr else 'Text extraction'} method")
        
        # Extract data
        if use_ocr:
            extracted_data = self.ocr_handler.extract_structured_data(str(pdf_path))
        else:
            extracted_data = self.pdf_extractor.extract_structured_data(str(pdf_path))
        
        # Extract fields
        extracted_fields = self.fibo_mapper.extract_fields(
            extracted_data["text"],
            extracted_data.get("tables", [])
        )
        
        # Map to FIBO
        fibo_data = self.fibo_mapper.map_to_fibo(extracted_fields)
        
        # Validate
        validation_result = None
        if validate:
            validation_result = self.validator.validate_all(extracted_fields, required_fields)
        
        return {
            "source_file": str(pdf_path),
            "extraction_method": "OCR" if use_ocr else "Text Extraction",
            "extracted_text": extracted_data["text"],
            "extracted_tables": extracted_data.get("tables", []),
            "extracted_fields": extracted_fields,
            "fibo_data": fibo_data,
            "validation": validation_result,
            "metadata": extracted_data.get("metadata", {})
        }
    
    def export_results(self, results: Dict[str, Any], output_dir: str, 
                      formats: list = ["json"]) -> Dict[str, str]:
        """
        Export extraction results to files.
        
        Args:
            results: Results from extract() method
            output_dir: Directory to save output files
            formats: List of formats to export (json, txt)
            
        Returns:
            Dictionary mapping format names to output file paths
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        source_name = Path(results["source_file"]).stem
        output_files = {}
        
        if "json" in formats:
            json_path = output_dir / f"{source_name}_fibo.json"
            self.fibo_mapper.export_to_json(results["fibo_data"], str(json_path))
            output_files["json"] = str(json_path)
        
        if "txt" in formats:
            txt_path = output_dir / f"{source_name}_extracted.txt"
            with open(txt_path, 'w', encoding='utf-8') as f:
                f.write("EXTRACTED TEXT:\n")
                f.write("=" * 50 + "\n")
                f.write(results["extracted_text"])
                f.write("\n\n")
                f.write("EXTRACTED FIELDS:\n")
                f.write("=" * 50 + "\n")
                for key, value in results["extracted_fields"].items():
                    f.write(f"{key}: {value}\n")
                f.write("\n")
                if results.get("validation"):
                    f.write(self.validator.get_validation_report(results["validation"]))
            output_files["txt"] = str(txt_path)
        
        return output_files


