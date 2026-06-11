"""Date utility functions for handling multiple date formats."""

from typing import Optional
from datetime import datetime


def convert_to_iso_format(date_str: str) -> Optional[str]:
    """
    Convert date string to ISO format (YYYY-MM-DD).
    
    Accepts:
    - MM-DD-YYYY
    - YYYY-MM-DD
    - MM/DD/YYYY
    - YYYY/MM/DD
    
    Args:
        date_str: Date string in various formats
        
    Returns:
        Date string in ISO format (YYYY-MM-DD) or None if invalid
    """
    if not date_str:
        return None
    
    date_str = date_str.strip()
    formats = [
        "%m-%d-%Y",
        "%Y-%m-%d",
        "%m/%d/%Y",
        "%Y/%m/%d",
        "%m-%d-%y",
        "%y-%m-%d",
    ]
    
    for fmt in formats:
        try:
            parsed = datetime.strptime(date_str, fmt)
            return parsed.strftime("%Y-%m-%d")
        except ValueError:
            continue
    
    return None


def format_dob_for_display(iso_date: str) -> str:
    """Convert ISO format date to MM-DD-YYYY for display."""
    try:
        parsed = datetime.strptime(iso_date, "%Y-%m-%d")
        return parsed.strftime("%m-%d-%Y")
    except ValueError:
        return iso_date
