# FIBO Mapping Appraisal PDF Extractor

A Python project for extracting structured data from PDF-based appraisal forms and mapping them to FIBO (Financial Industry Business Ontology) compatible formats. The tool supports both text-based and scanned (image-based) PDFs with automated OCR fallback.

## Features

### Core Capabilities

- **Dual Extraction Methods**: Automatically detects and handles both text-based and scanned PDFs
  - Text-based PDFs: Uses `pdfplumber` and `pdfminer.six` for direct text extraction
  - Scanned PDFs: Uses `pytesseract` for OCR-based extraction
- **FIBO Field Mapping**: Maps extracted appraisal form fields to FIBO-compatible data structures
- **Data Normalization**: Automatically normalizes extracted values (dates, numbers, addresses, etc.)
- **Data Validation**: Optional validation with error reporting and warnings
- **Table Extraction**: Extracts tabular data from PDFs
- **Multiple Export Formats**: Export results as JSON (FIBO format) or text files

### Special Features

- **Automated OCR Detection**: Automatically determines if a PDF requires OCR processing
- **FIBO-Compatible Output**: Structured output following FIBO ontology standards
- **Support for Image-Based PDFs**: Handles scanned documents with OCR fallback
- **Support for Text-Based PDFs**: Efficient extraction from native PDF text
- **Comprehensive Field Extraction**: Extracts common appraisal fields including:
  - Property address, type, and characteristics
  - Appraised value and date
  - Appraiser information and license
  - Property details (square footage, lot size, bedrooms, bathrooms, year built)

## Project Structure

```
FIBO-Mapping-Appraisal-PDF-Extractor/
├── src/
│   ├── __init__.py
│   ├── extractor.py          # Main orchestrator
│   ├── pdf_extractor.py      # Text-based PDF extraction
│   ├── ocr_handler.py        # OCR-based extraction
│   ├── fibo_mapper.py        # FIBO field mapping
│   └── validator.py          # Data validation
├── examples/
│   ├── extract_standard_pdf.py    # Example for text-based PDFs
│   └── extract_scanned_pdf.py     # Example for scanned PDFs
├── requirements.txt
└── README.md
```

## Installation

### Prerequisites

1. **Python 3.8+** (recommended: Python 3.10+)

2. **Tesseract OCR** (required for scanned PDF processing):
   - **Windows**: Download from [UB-Mannheim Tesseract](https://github.com/UB-Mannheim/tesseract/wiki)
   - **Linux**: `sudo apt-get install tesseract-ocr`
   - **macOS**: `brew install tesseract`

3. **Poppler** (required for PDF to image conversion):
   - **Windows**: Download from [Poppler for Windows](http://blog.alivate.com.au/poppler-windows/)
   - **Linux**: `sudo apt-get install poppler-utils`
   - **macOS**: `brew install poppler`

### Setup Steps

1. **Clone or download this repository**

2. **Create a virtual environment** (recommended):
   ```bash
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/macOS
   source venv/bin/activate
   ```

3. **Install Python dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Verify Tesseract installation**:
   ```bash
   tesseract --version
   ```

## Detailed Workflow

### 1. PDF Parsing

The system first attempts to determine the PDF type:

- **Text-based PDFs**: Contain selectable text that can be extracted directly
- **Scanned PDFs**: Contain images that require OCR processing

The detection is automatic based on the amount of extractable text. If text extraction yields minimal results, the system flags the PDF as scanned.

### 2. OCR Fallback

When a PDF is detected as scanned (or when OCR is explicitly requested):

1. PDF pages are converted to images using `pdf2image`
2. Each page image is processed with Tesseract OCR
3. Text is extracted from each image
4. Tables are detected and extracted from images (basic implementation)

### 3. Field Extraction and Mapping

The extracted text and tables are processed to identify appraisal form fields:

- **Pattern Matching**: Uses regex patterns to identify common appraisal fields
- **Table Parsing**: Extracts key-value pairs from table structures
- **Field Normalization**: 
  - Dates → ISO format (YYYY-MM-DD)
  - Numbers → Proper numeric types (removes currency symbols, commas)
  - Text → Title case normalization

### 4. FIBO Mapping

Extracted fields are mapped to FIBO-compatible structures:

```json
{
  "fibo:Property": {
    "fibo:hasAddress": {...},
    "fibo:hasPropertyType": "...",
    "fibo:hasAppraisedValue": {...},
    ...
  },
  "fibo:Appraisal": {
    "fibo:hasAppraisedValue": {...},
    "fibo:hasAppraisalDate": "...",
    "fibo:hasAppraiser": {...}
  }
}
```

### 5. Export/Validation

- **Validation**: Optional validation checks field types, ranges, and required fields
- **Export**: Results can be exported as:
  - JSON files (FIBO format)
  - Text files (human-readable format with validation reports)

## Usage Examples

### Example 1: Extract from Standard (Text-Based) PDF

```python
from src.extractor import AppraisalPDFExtractor

# Initialize extractor
extractor = AppraisalPDFExtractor()

# Extract data (auto-detects PDF type)
results = extractor.extract(
    pdf_path="appraisal_form.pdf",
    use_ocr=False,  # Force text extraction
    validate=True
)

# Display extracted fields
print("Extracted Fields:")
for key, value in results['extracted_fields'].items():
    print(f"{key}: {value}")

# Export results
extractor.export_results(results, "output", formats=["json", "txt"])
```

**Using the example script**:
```bash
python examples/extract_standard_pdf.py path/to/appraisal.pdf
```

### Example 2: Extract from Scanned PDF

```python
from src.extractor import AppraisalPDFExtractor

# Initialize extractor with OCR settings
extractor = AppraisalPDFExtractor(
    tesseract_cmd="C:/Program Files/Tesseract-OCR/tesseract.exe",  # Windows
    ocr_dpi=300  # Higher DPI for better quality
)

# Extract data using OCR
results = extractor.extract(
    pdf_path="scanned_appraisal.pdf",
    use_ocr=True,  # Force OCR
    validate=True
)

# Display results
print(results['fibo_data'])
```

**Using the example script**:
```bash
python examples/extract_scanned_pdf.py path/to/scanned_appraisal.pdf
```

### Example 3: Auto-Detection Mode

```python
from src.extractor import AppraisalPDFExtractor

extractor = AppraisalPDFExtractor()

# Let the system auto-detect PDF type
results = extractor.extract(
    pdf_path="unknown_type.pdf",
    use_ocr=None,  # Auto-detect
    validate=True,
    required_fields=["appraised_value", "property_address"]
)

# Check validation results
if results['validation']['is_valid']:
    print("✓ Data is valid")
else:
    print("✗ Validation errors found:")
    for error in results['validation']['errors']:
        print(f"  - {error}")
```

## Common Troubleshooting

### Issue: Tesseract Not Found

**Error**: `TesseractNotFoundError` or `tesseract is not installed`

**Solutions**:
1. Install Tesseract OCR (see Installation section)
2. If Tesseract is installed but not in PATH, specify the path:
   ```python
   extractor = AppraisalPDFExtractor(
       tesseract_cmd="C:/Program Files/Tesseract-OCR/tesseract.exe"
   )
   ```

### Issue: Poppler Not Found

**Error**: `pdf2image.exceptions.PDFInfoNotInstalledError`

**Solutions**:
1. Install Poppler utilities (see Installation section)
2. On Windows, add Poppler to PATH or specify the path in code:
   ```python
   from pdf2image import convert_from_path
   import os
   os.environ['PATH'] += r';C:\path\to\poppler\bin'
   ```

### Issue: Poor OCR Accuracy

**Symptoms**: Incorrect or missing text extraction from scanned PDFs

**Solutions**:
1. **Increase DPI**: Use higher DPI for better quality (slower processing):
   ```python
   extractor = AppraisalPDFExtractor(ocr_dpi=400)
   ```
2. **Improve PDF quality**: Ensure scanned PDFs are high resolution and clearly scanned
3. **Pre-process images**: Consider image preprocessing (contrast, noise reduction) before OCR

### Issue: Missing Fields

**Symptoms**: Expected fields are not extracted

**Solutions**:
1. **Check field patterns**: Review `src/fibo_mapper.py` to see supported field patterns
2. **Add custom patterns**: Extend `FIELD_PATTERNS` in `FIBOMapper` class
3. **Manual extraction**: Use `extractor.pdf_extractor.find_field_value()` with custom regex
4. **Check PDF format**: Verify the PDF contains the expected text/fields

### Issue: Validation Errors

**Symptoms**: Extracted data fails validation

**Solutions**:
1. **Review validation rules**: Check `src/validator.py` for validation logic
2. **Adjust validation**: Modify validation thresholds or disable validation:
   ```python
   results = extractor.extract(pdf_path, validate=False)
   ```
3. **Manual correction**: Review extracted fields and correct manually if needed

### Issue: Table Extraction Issues

**Symptoms**: Tables are not extracted correctly

**Solutions**:
1. **Use pdfplumber**: Ensure `use_pdfplumber=True` in `PDFExtractor` (default)
2. **Check table structure**: Verify tables are properly formatted in the PDF
3. **Manual table parsing**: Extract raw text and parse tables manually if needed

### Issue: Memory Errors with Large PDFs

**Symptoms**: Out of memory errors when processing large PDFs

**Solutions**:
1. **Process page by page**: Modify code to process one page at a time
2. **Reduce DPI**: Lower OCR DPI setting (e.g., 200 instead of 300)
3. **Increase system memory**: Allocate more RAM if possible

### Issue: Encoding Errors

**Symptoms**: Special characters not displaying correctly

**Solutions**:
1. **Specify encoding**: Ensure UTF-8 encoding is used:
   ```python
   with open(file, 'w', encoding='utf-8') as f:
       ...
   ```
2. **Check PDF encoding**: Verify source PDF encoding

## Advanced Usage

### Custom Field Patterns

Add custom field extraction patterns:

```python
from src.fibo_mapper import FIBOMapper

mapper = FIBOMapper()
mapper.FIELD_PATTERNS["custom_field"] = [
    r"custom\s+field[:\s]+(.+?)(?:\n|$)"
]

extracted = mapper.extract_fields(text, tables)
```

### Custom Validation Rules

Extend validation logic:

```python
from src.validator import DataValidator

validator = DataValidator()

# Add custom validation
def validate_custom_field(value):
    # Your validation logic
    return True, None

validator.validate_field("custom_field", value)
```

### Batch Processing

Process multiple PDFs:

```python
from pathlib import Path
from src.extractor import AppraisalPDFExtractor

extractor = AppraisalPDFExtractor()
pdf_dir = Path("appraisals")

for pdf_file in pdf_dir.glob("*.pdf"):
    print(f"Processing {pdf_file.name}...")
    results = extractor.extract(str(pdf_file))
    extractor.export_results(results, "output")
```

## Dependencies

- `pdfplumber` - PDF text and table extraction
- `pdfminer.six` - Alternative PDF text extraction
- `pytesseract` - OCR text extraction
- `Pillow` - Image processing
- `pdf2image` - PDF to image conversion
- `python-dateutil` - Date parsing
- `pandas` - Data manipulation (optional, for advanced use)
- `openpyxl` - Excel export (optional, for advanced use)

## License

This project is provided as-is for educational and development purposes.

## Contributing

Contributions are welcome! Areas for improvement:
- Enhanced table extraction algorithms
- Additional field pattern recognition
- Support for more PDF formats
- Improved OCR accuracy with preprocessing
- Additional export formats (XML, CSV, etc.)

## Support

For issues, questions, or contributions, please open an issue on the repository.


