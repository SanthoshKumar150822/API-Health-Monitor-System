"""
HTTP health check logic
"""
import time
import requests
from app.models.monitor import Monitor
from app.models.health_check import HealthCheckResult
from app.utils.helpers import parse_headers
import uuid


def check_endpoint(monitor: Monitor) -> HealthCheckResult:
    """
    Perform HTTP health check on monitor endpoint
    
    Returns:
        HealthCheckResult with status, response_time, error
    """
    try:
        # Parse headers
        headers = parse_headers(monitor.headers)
        
        # Start timer
        start_time = time.time()
        
        # Make HTTP request
        response = requests.request(
            method=monitor.http_method,
            url=monitor.endpoint_url,
            headers=headers,
            timeout=monitor.timeout,
            allow_redirects=True
        )
        
        # Calculate response time
        response_time_ms = (time.time() - start_time) * 1000
        
        # Determine health status
        is_healthy = response.status_code == monitor.expected_status_code
        
        # Check response body if specified
        if monitor.expected_response_body and is_healthy:
            if monitor.expected_response_body not in response.text:
                is_healthy = False
        
        return HealthCheckResult(
            id=str(uuid.uuid4()),
            monitor_id=monitor.id,
            status="healthy" if is_healthy else "unhealthy",
            status_code=response.status_code,
            response_time_ms=round(response_time_ms, 2),
            error_message=None if is_healthy else f"Expected {monitor.expected_status_code}, got {response.status_code}"
        )
        
    except requests.exceptions.Timeout:
        return HealthCheckResult(
            id=str(uuid.uuid4()),
            monitor_id=monitor.id,
            status="unhealthy",
            status_code=None,
            response_time_ms=None,
            error_message=f"Timeout after {monitor.timeout}s"
        )
    
    except requests.exceptions.ConnectionError as e:
        return HealthCheckResult(
            id=str(uuid.uuid4()),
            monitor_id=monitor.id,
            status="unhealthy",
            status_code=None,
            response_time_ms=None,
            error_message=f"Connection error: {str(e)[:200]}"
        )
    
    except Exception as e:
        return HealthCheckResult(
            id=str(uuid.uuid4()),
            monitor_id=monitor.id,
            status="unhealthy",
            status_code=None,
            response_time_ms=None,
            error_message=f"Error: {str(e)[:200]}"
        )