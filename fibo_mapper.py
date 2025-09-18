"""
FIBO Mapper Module
Maps extracted appraisal form fields to FIBO-compatible formats
"""

import re
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime
import json

logger = logging.getLogger(__name__)


class FIBOMapper:
    """Maps extracted fields to FIBO (Financial Industry Business Ontology) compatible formats."""
    
    # Common appraisal form field patterns
    FIELD_PATTERNS = {
        "property_address": [
            r"property\s+address[:\s]+(.+?)(?:\n|$)",
            r"address[:\s]+(.+?)(?:\n|$)",
            r"location[:\s]+(.+?)(?:\n|$)"
        ],
        "property_type": [
            r"property\s+type[:\s]+(.+?)(?:\n|$)",
            r"type[:\s]+(.+?)(?:\n|$)"
        ],
        "appraised_value": [
            r"appraised\s+value[:\s]+\$?([\d,]+\.?\d*)",
            r"appraisal\s+value[:\s]+\$?([\d,]+\.?\d*)",
            r"value[:\s]+\$?([\d,]+\.?\d*)"
        ],
        "appraisal_date": [
            r"appraisal\s+date[:\s]+(.+?)(?:\n|$)",
            r"date\s+of\s+appraisal[:\s]+(.+?)(?:\n|$)",
            r"effective\s+date[:\s]+(.+?)(?:\n|$)"
        ],
        "appraiser_name": [
            r"appraiser[:\s]+(.+?)(?:\n|$)",
            r"appraised\s+by[:\s]+(.+?)(?:\n|$)"
        ],
        "appraiser_license": [
            r"license\s+number[:\s]+(.+?)(?:\n|$)",
            r"license[:\s]+(.+?)(?:\n|$)"
        ],
        "square_footage": [
            r"square\s+footage[:\s]+([\d,]+)",
            r"sq\.?\s*ft\.?[:\s]+([\d,]+)",
            r"area[:\s]+([\d,]+)\s*(?:sq|square)"
        ],
        "lot_size": [
            r"lot\s+size[:\s]+([\d,]+\.?\d*)",
            r"lot\s+area[:\s]+([\d,]+\.?\d*)"
        ],
        "year_built": [
            r"year\s+built[:\s]+(\d{4})",
            r"built[:\s]+(\d{4})"
        ],
        "number_of_bedrooms": [
            r"bedrooms?[:\s]+(\d+)",
            r"bed[:\s]+(\d+)"
        ],
        "number_of_bathrooms": [
            r"bathrooms?[:\s]+([\d.]+)",
            r"bath[:\s]+([\d.]+)"
        ]
    }
    
    def __init__(self):
        """Initialize FIBO mapper."""
        self.mapped_data = {}
    
    def normalize_value(self, field_name: str, value: str) -> Any:
        """
        Normalize field value based on field type.
        
        Args:
            field_name: Name of the field
            value: Raw extracted value
            
        Returns:
            Normalized value
        """
        if not value:
            return None
        
        value = value.strip()
        
        # Numeric fields
        if "value" in field_name.lower() or "price" in field_name.lower():
            # Remove currency symbols and commas
            cleaned = re.sub(r'[^\d.]', '', value)
            try:
                return float(cleaned)
            except:
                return value
        
        if "square_footage" in field_name or "lot_size" in field_name:
            cleaned = re.sub(r'[^\d.]', '', value)
            try:
                return float(cleaned)
            except:
                return value
        
        if "bedroom" in field_name or "bathroom" in field_name:
            try:
                return float(value)
            except:
                return value
        
        if "year" in field_name.lower():
            try:
                year = int(value)
                if 1800 <= year <= datetime.now().year + 1:
                    return year
            except:
                pass
        
        # Date fields
        if "date" in field_name.lower():
            return self._parse_date(value)
        
        # Text fields - capitalize properly
        return value.title() if value else None
    
    def _parse_date(self, date_str: str) -> Optional[str]:
        """
        Parse date string to ISO format.
        
        Args:
            date_str: Date string in various formats
            
        Returns:
            ISO format date string (YYYY-MM-DD) or None
        """
        if not date_str:
            return None
        
        # Common date formats
        date_formats = [
            "%m/%d/%Y",
            "%m-%d-%Y",
            "%Y-%m-%d",
            "%B %d, %Y",
            "%b %d, %Y",
            "%d %B %Y",
            "%d %b %Y"
        ]
        
        for fmt in date_formats:
            try:
                dt = datetime.strptime(date_str.strip(), fmt)
                return dt.strftime("%Y-%m-%d")
            except:
                continue
        
        # If no format matches, return original
        return date_str
    
    def extract_fields(self, text: str, tables: List[List[List[str]]] = None) -> Dict[str, Any]:
        """
        Extract fields from text and tables using pattern matching.
        
        Args:
            text: Extracted text from PDF
            tables: Extracted tables from PDF
            
        Returns:
            Dictionary of extracted fields
        """
        extracted = {}
        
        # Extract from text using patterns
        for field_name, patterns in self.FIELD_PATTERNS.items():
            for pattern in patterns:
                match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
                if match:
                    value = match.group(1).strip()
                    if value:
                        extracted[field_name] = self.normalize_value(field_name, value)
                        break
        
        # Extract from tables
        if tables:
            extracted.update(self._extract_from_tables(tables))
        
        return extracted
    
    def _extract_from_tables(self, tables: List[List[List[str]]]) -> Dict[str, Any]:
        """
        Extract fields from table structures.
        
        Args:
            tables: List of tables (list of rows, each row is list of cells)
            
        Returns:
            Dictionary of extracted fields
        """
        extracted = {}
        
        for table in tables:
            if not table:
                continue
            
            # Look for key-value pairs in tables
            for row in table:
                if len(row) >= 2:
                    key = " ".join(str(cell) for cell in row[:len(row)//2] if cell).lower()
                    value = " ".join(str(cell) for cell in row[len(row)//2:] if cell)
                    
                    # Match key to known fields
                    for field_name, patterns in self.FIELD_PATTERNS.items():
                        for pattern in patterns:
                            if re.search(pattern.replace(r"(.+?)", "").replace(r"([\d,]+\.?\d*)", ""), 
                                        key, re.IGNORECASE):
                                if value:
                                    extracted[field_name] = self.normalize_value(field_name, value)
                                    break
                        if field_name in extracted:
                            break
        
        return extracted
    
    def map_to_fibo(self, extracted_fields: Dict[str, Any]) -> Dict[str, Any]:
        """
        Map extracted fields to FIBO-compatible structure.
        
        Args:
            extracted_fields: Dictionary of extracted field values
            
        Returns:
            FIBO-compatible data structure
        """
        fibo_data = {
            "fibo:Property": {
                "fibo:hasAddress": {
                    "fibo-fnd-plc-adr:hasStreetAddress": extracted_fields.get("property_address"),
                    "fibo-fnd-plc-adr:hasPostalCode": None  # Could be extracted separately
                },
                "fibo:hasPropertyType": extracted_fields.get("property_type"),
                "fibo:hasSquareFootage": extracted_fields.get("square_footage"),
                "fibo:hasLotSize": extracted_fields.get("lot_size"),
                "fibo:hasYearBuilt": extracted_fields.get("year_built"),
                "fibo:hasNumberOfBedrooms": extracted_fields.get("number_of_bedrooms"),
                "fibo:hasNumberOfBathrooms": extracted_fields.get("number_of_bathrooms")
            },
            "fibo:Appraisal": {
                "fibo:hasAppraisedValue": {
                    "fibo-fnd-acc-cur:hasAmount": extracted_fields.get("appraised_value"),
                    "fibo-fnd-acc-cur:hasCurrency": "USD"  # Default, could be extracted
                },
                "fibo:hasAppraisalDate": extracted_fields.get("appraisal_date"),
                "fibo:hasAppraiser": {
                    "fibo-fnd-aap-agt:hasName": extracted_fields.get("appraiser_name"),
                    "fibo-fnd-aap-agt:hasLicenseNumber": extracted_fields.get("appraiser_license")
                }
            },
            "extraction_metadata": {
                "extraction_timestamp": datetime.now().isoformat(),
                "fields_extracted": list(extracted_fields.keys())
            }
        }
        
        # Remove None values for cleaner output
        return self._remove_none_values(fibo_data)
    
    def _remove_none_values(self, data: Any) -> Any:
        """Recursively remove None values from dictionary."""
        if isinstance(data, dict):
            return {k: self._remove_none_values(v) for k, v in data.items() if v is not None}
        elif isinstance(data, list):
            return [self._remove_none_values(item) for item in data if item is not None]
        else:
            return data
    
    def export_to_json(self, fibo_data: Dict[str, Any], output_path: str):
        """
        Export FIBO data to JSON file.
        
        Args:
            fibo_data: FIBO-compatible data structure
            output_path: Path to output JSON file
        """
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(fibo_data, f, indent=2, ensure_ascii=False)
        logger.info(f"FIBO data exported to {output_path}")



