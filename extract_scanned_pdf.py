"""
Example: Extract data from scanned (image-based) PDF appraisal forms

This script demonstrates how to extract structured data from PDFs that contain
scanned images using OCR (Optical Character Recognition).
"""

import sys
import logging
from pathlib import Path

# Add parent directory to path to import src modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.extractor import AppraisalPDFExtractor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

def main():
    """Main function to demonstrate scanned PDF extraction."""
    
    # Initialize extractor
    # Note: Make sure Tesseract OCR is installed
    # Windows: Download from https://github.com/UB-Mannheim/tesseract/wiki
    # Linux: sudo apt-get install tesseract-ocr
    # macOS: brew install tesseract
    
    # If tesseract is not in PATH, specify the path:
    # extractor = AppraisalPDFExtractor(tesseract_cmd="C:/Program Files/Tesseract-OCR/tesseract.exe")
    
    extractor = AppraisalPDFExtractor(ocr_dpi=300)  # Higher DPI for better quality
    
    # Example PDF path (replace with your PDF path)
    pdf_path = "sample_scanned_appraisal.pdf"
    
    if not Path(pdf_path).exists():
        print(f"Error: PDF file not found: {pdf_path}")
        print("\nPlease provide a PDF file path as an argument or update the script.")
        print("Usage: python extract_scanned_pdf.py <path_to_pdf>")
        if len(sys.argv) > 1:
            pdf_path = sys.argv[1]
        else:
            return
    
    try:
        print(f"Extracting data from scanned PDF: {pdf_path}")
        print("-" * 50)
        print("Note: OCR processing may take longer than text extraction.")
        print()
        
        # Extract data (force OCR for scanned PDFs)
        results = extractor.extract(
            pdf_path=pdf_path,
            use_ocr=True,  # Force OCR for scanned PDFs
            validate=True
        )
        
        # Display results
        print("\nEXTRACTION SUMMARY:")
        print("=" * 50)
        print(f"Method: {results['extraction_method']}")
        print(f"Pages: {results['metadata'].get('num_pages', 'N/A')}")
        print(f"\nExtracted Fields ({len(results['extracted_fields'])}):")
        for key, value in results['extracted_fields'].items():
            print(f"  - {key}: {value}")
        
        # Display validation results
        if results.get('validation'):
            print("\n" + extractor.validator.get_validation_report(results['validation']))
        
        # Display FIBO data preview
        print("\nFIBO DATA PREVIEW:")
        print("=" * 50)
        import json
        print(json.dumps(results['fibo_data'], indent=2))
        
        # Export results
        output_dir = "output"
        output_files = extractor.export_results(results, output_dir, formats=["json", "txt"])
        
        print(f"\nResults exported to:")
        for fmt, path in output_files.items():
            print(f"  - {fmt.upper()}: {path}")
        
        print("\nNote: OCR accuracy depends on image quality.")
        print("For better results, ensure PDFs are high resolution and clearly scanned.")
        
    except FileNotFoundError as e:
        print(f"Error: {str(e)}")
        return 1
    except Exception as e:
        print(f"Error during extraction: {str(e)}")
        print("\nTroubleshooting:")
        print("1. Ensure Tesseract OCR is installed")
        print("2. Check that the PDF file is accessible")
        print("3. Verify image quality of scanned PDF")
        logging.exception("Extraction failed")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())



