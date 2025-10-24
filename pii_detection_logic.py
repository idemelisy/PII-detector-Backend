import re
from typing import Dict, List, Any

def detect_pii(text: str) -> Dict[str, Any]:
    """
    Detect Personally Identifiable Information in text
    Returns a dictionary with detection results
    """
    detected_types = []
    masked_text = text
    
    # Email detection
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    emails = re.findall(email_pattern, text)
    if emails:
        detected_types.append("email")
        for email in emails:
            masked_text = masked_text.replace(email, "[EMAIL]")
    
    # Phone number detection (various formats)
    phone_patterns = [
        r'\b\d{3}-\d{3}-\d{4}\b',  # 123-456-7890
        r'\b\(\d{3}\)\s*\d{3}-\d{4}\b',  # (123) 456-7890
        r'\b\d{3}\.\d{3}\.\d{4}\b',  # 123.456.7890
        r'\b\d{10}\b',  # 1234567890
    ]
    
    for pattern in phone_patterns:
        phones = re.findall(pattern, text)
        if phones:
            detected_types.append("phone")
            for phone in phones:
                masked_text = masked_text.replace(phone, "[PHONE]")
    
    # SSN detection (basic pattern)
    ssn_pattern = r'\b\d{3}-\d{2}-\d{4}\b'
    ssns = re.findall(ssn_pattern, text)
    if ssns:
        detected_types.append("ssn")
        for ssn in ssns:
            masked_text = masked_text.replace(ssn, "[SSN]")
    
    # Credit card detection (basic pattern)
    cc_pattern = r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b'
    ccs = re.findall(cc_pattern, text)
    if ccs:
        detected_types.append("credit_card")
        for cc in ccs:
            masked_text = masked_text.replace(cc, "[CREDIT_CARD]")
    
    return {
        "has_pii": len(detected_types) > 0,
        "detected_types": list(set(detected_types)),
        "masked_text": masked_text,
        "original_text": text
    }
