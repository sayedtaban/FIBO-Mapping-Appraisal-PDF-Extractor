"""
Example: Extract data from standard (text-based) PDF appraisal forms

This script demonstrates how to extract structured data from PDFs that contain
selectable text (not scanned images).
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
    """Main function to demonstrate standard PDF extraction."""
    
    # Initialize extractor
    extractor = AppraisalPDFExtractor()
    
    # Example PDF path (replace with your PDF path)
    pdf_path = "sample_appraisal.pdf"
    
    if not Path(pdf_path).exists():
        print(f"Error: PDF file not found: {pdf_path}")
        print("\nPlease provide a PDF file path as an argument or update the script.")
        print("Usage: python extract_standard_pdf.py <path_to_pdf>")
        if len(sys.argv) > 1:
            pdf_path = sys.argv[1]
        else:
            return
    
    try:
        print(f"Extracting data from: {pdf_path}")
        print("-" * 50)
        
        # Extract data (force text extraction, not OCR)
        results = extractor.extract(
            pdf_path=pdf_path,
            use_ocr=False,  # Force text extraction for standard PDFs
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
        
    except Exception as e:
        print(f"Error during extraction: {str(e)}")
        logging.exception("Extraction failed")
        return 1
    
    return 0

if __name__ == "__main__":
    exit(main())


