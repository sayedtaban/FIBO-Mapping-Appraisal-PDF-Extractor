"""
Validator Module
Provides data validation for extracted appraisal form fields
"""

import re
import logging
from typing import Dict, List, Optional, Tuple, Any
from datetime import datetime

logger = logging.getLogger(__name__)


class DataValidator:
    """Validates extracted appraisal form data."""
    
    def __init__(self):
        """Initialize validator."""
        self.validation_errors = []
        self.validation_warnings = []
    
    def validate_field(self, field_name: str, value: Any, field_type: str = None) -> Tuple[bool, Optional[str]]:
        """
        Validate a single field.
        
        Args:
            field_name: Name of the field
            value: Value to validate
            field_type: Expected type (optional, will be inferred)
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        if value is None:
            return True, None  # None values are handled separately
        
        # Type-specific validation
        if "value" in field_name.lower() or "price" in field_name.lower():
            return self._validate_numeric(value, min_value=0, max_value=1000000000)
        
        if "square_footage" in field_name or "lot_size" in field_name:
            return self._validate_numeric(value, min_value=0, max_value=10000000)
        
        if "bedroom" in field_name:
            return self._validate_numeric(value, min_value=0, max_value=20, is_integer=True)
        
        if "bathroom" in field_name:
            return self._validate_numeric(value, min_value=0, max_value=20)
        
        if "year" in field_name.lower():
            return self._validate_year(value)
        
        if "date" in field_name.lower():
            return self._validate_date(value)
        
        if "address" in field_name.lower():
            return self._validate_address(value)
        
        if "license" in field_name.lower():
            return self._validate_license(value)
        
        # Default: just check if not empty
        if isinstance(value, str) and not value.strip():
            return False, f"{field_name} is empty"
        
        return True, None
    
    def _validate_numeric(self, value: Any, min_value: float = None, 
                         max_value: float = None, is_integer: bool = False) -> Tuple[bool, Optional[str]]:
        """Validate numeric value."""
        try:
            num_value = float(value) if not is_integer else int(float(value))
            
            if min_value is not None and num_value < min_value:
                return False, f"Value {num_value} is below minimum {min_value}"
            
            if max_value is not None and num_value > max_value:
                return False, f"Value {num_value} is above maximum {max_value}"
            
            return True, None
        except (ValueError, TypeError):
            return False, f"Value '{value}' is not a valid number"
    
    def _validate_year(self, value: Any) -> Tuple[bool, Optional[str]]:
        """Validate year value."""
        try:
            year = int(value)
            current_year = datetime.now().year
            
            if year < 1800:
                return False, f"Year {year} is too early (before 1800)"
            
            if year > current_year + 1:
                return False, f"Year {year} is in the future"
            
            return True, None
        except (ValueError, TypeError):
            return False, f"Value '{value}' is not a valid year"
    
    def _validate_date(self, value: Any) -> Tuple[bool, Optional[str]]:
        """Validate date value."""
        if isinstance(value, str):
            # Check if it's in ISO format or other common formats
            date_formats = [
                "%Y-%m-%d",
                "%m/%d/%Y",
                "%m-%d-%Y",
                "%B %d, %Y"
            ]
            
            for fmt in date_formats:
                try:
                    datetime.strptime(value, fmt)
                    return True, None
                except:
                    continue
            
            return False, f"Date '{value}' is not in a recognized format"
        
        return True, None
    
    def _validate_address(self, value: Any) -> Tuple[bool, Optional[str]]:
        """Validate address value."""
        if not isinstance(value, str):
            return False, "Address must be a string"
        
        if len(value.strip()) < 5:
            return False, "Address is too short"
        
        # Basic address pattern check
        if not re.search(r'\d+', value):  # Should contain at least one number
            return False, "Address should contain a street number"
        
        return True, None
    
    def _validate_license(self, value: Any) -> Tuple[bool, Optional[str]]:
        """Validate license number."""
        if not isinstance(value, str):
            return False, "License number must be a string"
        
        if len(value.strip()) < 3:
            return False, "License number is too short"
        
        return True, None
    
    def validate_all(self, extracted_fields: Dict[str, Any], 
                    required_fields: List[str] = None) -> Dict[str, Any]:
        """
        Validate all extracted fields.
        
        Args:
            extracted_fields: Dictionary of extracted fields
            required_fields: List of required field names (optional)
            
        Returns:
            Dictionary with validation results
        """
        self.validation_errors = []
        self.validation_warnings = []
        
        # Check required fields
        if required_fields:
            for field in required_fields:
                if field not in extracted_fields or extracted_fields[field] is None:
                    self.validation_errors.append(f"Required field '{field}' is missing")
        
        # Validate each field
        for field_name, value in extracted_fields.items():
            is_valid, error_msg = self.validate_field(field_name, value)
            
            if not is_valid:
                self.validation_errors.append(f"{field_name}: {error_msg}")
            elif value is None:
                self.validation_warnings.append(f"Field '{field_name}' has no value")
        
        return {
            "is_valid": len(self.validation_errors) == 0,
            "errors": self.validation_errors,
            "warnings": self.validation_warnings,
            "validated_fields": len(extracted_fields),
            "error_count": len(self.validation_errors),
            "warning_count": len(self.validation_warnings)
        }
    
    def get_validation_report(self, validation_result: Dict[str, Any]) -> str:
        """
        Generate a human-readable validation report.
        
        Args:
            validation_result: Result from validate_all()
            
        Returns:
            Formatted validation report string
        """
        report = []
        report.append("=" * 50)
        report.append("VALIDATION REPORT")
        report.append("=" * 50)
        report.append(f"Status: {'✓ VALID' if validation_result['is_valid'] else '✗ INVALID'}")
        report.append(f"Fields Validated: {validation_result['validated_fields']}")
        report.append(f"Errors: {validation_result['error_count']}")
        report.append(f"Warnings: {validation_result['warning_count']}")
        report.append("")
        
        if validation_result['errors']:
            report.append("ERRORS:")
            for error in validation_result['errors']:
                report.append(f"  ✗ {error}")
            report.append("")
        
        if validation_result['warnings']:
            report.append("WARNINGS:")
            for warning in validation_result['warnings']:
                report.append(f"  ⚠ {warning}")
            report.append("")
        
        report.append("=" * 50)
        return "\n".join(report)


