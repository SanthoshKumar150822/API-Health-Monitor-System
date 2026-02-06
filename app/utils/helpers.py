import json
from typing import Dict, Optional


def parse_headers(headers_str: Optional[str]) -> Dict[str, str]:
    """Parse headers from JSON string to dict"""
    if not headers_str:
        return {}
    
    try:
        return json.loads(headers_str)
    except json.JSONDecodeError:
        return {}


def format_response_time(ms: Optional[float]) -> str:
    """Format response time for display"""
    if ms is None:
        return "N/A"
    
    if ms < 1000:
        return f"{ms:.0f}ms"
    else:
        return f"{ms/1000:.2f}s"


def is_healthy_status_code(code: int) -> bool:
    """Check if HTTP status code indicates health"""
    return 200 <= code < 300


def truncate_error(error: str, max_length: int = 500) -> str:
    """Truncate long error messages"""
    if len(error) <= max_length:
        return error
    return error[:max_length] + "..."