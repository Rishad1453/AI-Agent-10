"""
Privacy Filter Node - Detects and redacts sensitive information
Includes: Emails, phone numbers, credit cards, addresses, SSN, API keys
"""

import re
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass
from enum import Enum


class SensitiveDataType(Enum):
    """Enumeration of sensitive data types"""
    EMAIL = "EMAIL"
    PHONE = "PHONE"
    CREDIT_CARD = "CREDIT_CARD"
    ADDRESS = "ADDRESS"
    SSN = "SSN"
    API_KEY = "API_KEY"
    IP_ADDRESS = "IP_ADDRESS"
    BANK_ACCOUNT = "BANK_ACCOUNT"


@dataclass
class RedactionResult:
    """Result of a redaction operation"""
    original_text: str
    redacted_text: str
    found_items: List[Tuple[SensitiveDataType, str, int, int]]  # (type, value, start, end)
    is_safe: bool
    confidence: float


class PrivacyFilter:
    """
    Privacy Filter Node: Detects and redacts sensitive information before LLM processing
    
    Patterns detected:
    - Emails: user@example.com
    - Phone: (123) 456-7890 or 123-456-7890 or 1234567890
    - Credit Cards: XXXX-XXXX-XXXX-XXXX (4-4-4-4 format)
    - Addresses: Street patterns with numbers, cities, states, zip codes
    - SSN: XXX-XX-XXXX or XXXXXXXXX
    - API Keys: Common patterns for API keys
    - IP Addresses: XXX.XXX.XXX.XXX
    - Bank Accounts: Account number patterns
    """
    
    def __init__(self, strict_mode: bool = True):
        """
        Initialize Privacy Filter
        
        Args:
            strict_mode: If True, redacts even ambiguous patterns. If False, redacts only clear patterns.
        """
        self.strict_mode = strict_mode
        self._compile_patterns()
    
    def _compile_patterns(self):
        """Compile regex patterns for sensitive data detection"""
        
        # Email addresses: standard RFC 5322 simplified pattern
        self.email_pattern = re.compile(
            r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            re.UNICODE
        )
        
        # Phone numbers: multiple formats
        self.phone_pattern = re.compile(
            r'(?:\+?1[-.\s]?)?\(?([0-9]{3})\)?[-.\s]?([0-9]{3})[-.\s]?([0-9]{4})\b',
            re.UNICODE
        )
        
        # Credit card numbers: 4-4-4-4, 4-6-5, or 16 continuous digits
        self.credit_card_pattern = re.compile(
            r'\b(?:\d{4}[-\s]?){3}\d{4}\b|\b\d{4}[-\s]\d{6}[-\s]\d{5}\b|\b\d{16}\b',
            re.UNICODE
        )
        
        # US Social Security Number: XXX-XX-XXXX or XXXXXXXXX
        self.ssn_pattern = re.compile(
            r'\b(?:\d{3}-\d{2}-\d{4}|\d{9})\b',
            re.UNICODE
        )
        
        # IP Address: XXX.XXX.XXX.XXX
        self.ip_pattern = re.compile(
            r'\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}'
            r'(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\b',
            re.UNICODE
        )
        
        # API Key patterns: common formats (sk-, pk-, api_, token=)
        self.api_key_pattern = re.compile(
            r'(?:sk[-_]live[-_][A-Za-z0-9]{20,}|'
            r'pk[-_]live[-_][A-Za-z0-9]{20,}|'
            r'api[-_]key[=:]?\s*[A-Za-z0-9]{20,}|'
            r'token[=:]?\s*[A-Za-z0-9]{20,})',
            re.IGNORECASE
        )
        
        # US Address pattern: number + street words + city + state + zip
        self.address_pattern = re.compile(
            r'\b\d+\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Lane|Ln|Drive|Dr|Court|Ct)[.,]?\s+'
            r'[A-Za-z\s]+[,]?\s+[A-Z]{2}\s+\d{5}(?:-\d{4})?\b',
            re.UNICODE
        )
        
        # Bank Account pattern: account numbers with 8-17 digits, possibly separated
        self.bank_account_pattern = re.compile(
            r'(?:account|acct|acc)(?:\s*#|:)?\s*(?:\d{4}[-\s]?){2,}(?:\d{4})',
            re.IGNORECASE
        )
    
    def detect_sensitive_data(self, text: str) -> List[Tuple[SensitiveDataType, str, int, int]]:
        """
        Detect all sensitive data in the given text
        
        Returns:
            List of (data_type, matched_text, start_position, end_position)
        """
        findings = []
        
        # Email detection
        for match in self.email_pattern.finditer(text):
            findings.append((
                SensitiveDataType.EMAIL,
                match.group(),
                match.start(),
                match.end()
            ))
        
        # Phone detection
        for match in self.phone_pattern.finditer(text):
            findings.append((
                SensitiveDataType.PHONE,
                match.group(),
                match.start(),
                match.end()
            ))
        
        # Credit card detection
        for match in self.credit_card_pattern.finditer(text):
            findings.append((
                SensitiveDataType.CREDIT_CARD,
                match.group(),
                match.start(),
                match.end()
            ))
        
        # SSN detection (only in strict mode or if matches clear pattern)
        for match in self.ssn_pattern.finditer(text):
            # Additional validation: must be in context suggesting SSN
            matched_text = match.group()
            # Avoid matching common numbers like dates
            if self._is_valid_ssn(matched_text):
                findings.append((
                    SensitiveDataType.SSN,
                    matched_text,
                    match.start(),
                    match.end()
                ))
        
        # IP Address detection
        for match in self.ip_pattern.finditer(text):
            findings.append((
                SensitiveDataType.IP_ADDRESS,
                match.group(),
                match.start(),
                match.end()
            ))
        
        # API Key detection
        for match in self.api_key_pattern.finditer(text):
            findings.append((
                SensitiveDataType.API_KEY,
                match.group(),
                match.start(),
                match.end()
            ))
        
        # Address detection
        for match in self.address_pattern.finditer(text):
            findings.append((
                SensitiveDataType.ADDRESS,
                match.group(),
                match.start(),
                match.end()
            ))
        
        # Bank account detection (in strict mode)
        if self.strict_mode:
            for match in self.bank_account_pattern.finditer(text):
                findings.append((
                    SensitiveDataType.BANK_ACCOUNT,
                    match.group(),
                    match.start(),
                    match.end()
                ))
        
        # Sort by position for proper redaction
        findings.sort(key=lambda x: x[2])
        
        return findings
    
    def _is_valid_ssn(self, ssn_text: str) -> bool:
        """
        Validate SSN format to avoid false positives
        - Area number (first 3 digits) cannot be 000, 666, or 900-999
        - Group number (middle 2 digits) cannot be 00
        - Serial number (last 4 digits) cannot be 0000
        """
        # Remove dashes
        digits = ssn_text.replace('-', '')
        
        if len(digits) != 9:
            return False
        
        area = int(digits[0:3])
        group = int(digits[3:5])
        serial = int(digits[5:9])
        
        # Invalid area numbers
        if area == 0 or area == 666 or area >= 900:
            return False
        
        # Invalid group
        if group == 0:
            return False
        
        # Invalid serial
        if serial == 0:
            return False
        
        return True
    
    def redact(self, text: str, redaction_token: str = "[REDACTED]") -> RedactionResult:
        """
        Redact all sensitive information from text
        
        Args:
            text: Input text to redact
            redaction_token: Token to replace sensitive data with (default: [REDACTED])
        
        Returns:
            RedactionResult containing redacted text and findings
        """
        findings = self.detect_sensitive_data(text)
        
        # Create custom redaction tokens with type information
        redacted_text = text
        offset = 0
        
        for data_type, matched_text, start, end in findings:
            token = f"[{data_type.value}]"
            redacted_text = redacted_text[:start + offset] + token + redacted_text[end + offset:]
            offset += len(token) - (end - start)
        
        is_safe = len(findings) == 0
        confidence = 1.0 if is_safe else max(0.0, 1.0 - (len(findings) * 0.1))
        
        return RedactionResult(
            original_text=text,
            redacted_text=redacted_text,
            found_items=findings,
            is_safe=is_safe,
            confidence=confidence
        )
    
    def redact_simple(self, text: str) -> str:
        """
        Simple redaction: just return redacted text
        """
        return self.redact(text).redacted_text
    
    def get_redaction_report(self, text: str) -> Dict:
        """
        Generate a detailed report of sensitive data found
        """
        result = self.redact(text)
        
        # Categorize findings
        findings_by_type = {}
        for data_type, matched_text, start, end in result.found_items:
            if data_type not in findings_by_type:
                findings_by_type[data_type] = []
            findings_by_type[data_type].append(matched_text)
        
        return {
            "original_text": result.original_text,
            "redacted_text": result.redacted_text,
            "is_safe": result.is_safe,
            "confidence": result.confidence,
            "total_findings": len(result.found_items),
            "findings_by_type": {k.value: v for k, v in findings_by_type.items()}
        }


if __name__ == "__main__":
    # Example usage
    privacy_filter = PrivacyFilter(strict_mode=True)
    
    # Test cases
    test_inputs = [
        "My email is john.doe@company.com and phone is (555) 123-4567",
        "Credit card: xxxx-xxxx-xxxxx, expires 12/25",
        "Address: 123 Main Street, Springfield, IL 62701",
        "SSN: 123-45-6789 and API key: sk_test_example123456789",
        "Hello, how can I help you today?"
    ]
    
    print("=" * 80)
    print("PRIVACY FILTER - TEST CASES")
    print("=" * 80)
    
    for i, test_input in enumerate(test_inputs, 1):
        print(f"\nTest Case {i}:")
        print(f"Input:  {test_input}")
        result = privacy_filter.redact(test_input)
        print(f"Output: {result.redacted_text}")
        print(f"Safe:   {result.is_safe}")
        print(f"Found:  {len(result.found_items)} sensitive items")
        for data_type, value, _, _ in result.found_items:
            print(f"  - {data_type.value}: {value}")
