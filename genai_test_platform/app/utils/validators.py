"""
Validators - Additional validation utilities
"""
import re
from typing import Dict, List, Tuple


def validate_test_case_schema(test_case: Dict) -> Tuple[bool, List[str]]:
    """Validate test case against expected schema"""
    errors = []
    
    required = ["id", "endpoint", "method", "title", "expected"]
    for field in required:
        if field not in test_case:
            errors.append(f"Missing required field: {field}")
    
    if "id" in test_case:
        test_id = test_case["id"]
        if not re.match(r"^TC-[A-Z]+-\d+$", test_id):
            errors.append(f"Invalid ID format: {test_id}. Expected: TC-XXX-001")
    
    if "endpoint" in test_case:
        endpoint = test_case["endpoint"]
        if not endpoint.startswith("/"):
            errors.append(f"Endpoint must start with '/': {endpoint}")
    
    if "method" in test_case:
        method = test_case["method"].upper()
        valid_methods = ["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"]
        if method not in valid_methods:
            errors.append(f"Invalid HTTP method: {method}")
    
    if "expected" in test_case:
        expected = test_case["expected"]
        if not isinstance(expected, dict):
            errors.append("'expected' must be a dictionary")
        elif "status" not in expected:
            errors.append("'expected' must contain 'status' field")
    
    if "priority" in test_case:
        priority = test_case["priority"]
        if priority not in ["High", "Medium", "Low"]:
            errors.append(f"Invalid priority: {priority}")
    
    return len(errors) == 0, errors


def validate_openapi_spec(spec: Dict) -> Tuple[bool, List[str]]:
    """Validate OpenAPI specification structure"""
    errors = []
    
    if "openapi" not in spec and "swagger" not in spec:
        errors.append("Missing 'openapi' or 'swagger' version field")
    
    if "paths" not in spec:
        errors.append("Missing 'paths' field")
    
    if "paths" in spec:
        paths = spec["paths"]
        if not isinstance(paths, dict):
            errors.append("'paths' must be a dictionary")
        else:
            for path, methods in paths.items():
                if not path.startswith("/"):
                    errors.append(f"Path must start with '/': {path}")
                
                if not isinstance(methods, dict):
                    errors.append(f"Methods for path {path} must be a dictionary")
    
    return len(errors) == 0, errors


def sanitize_filename(filename: str) -> str:
    """Sanitize filename for safe file system usage"""
    filename = re.sub(r'[<>:"/\\|?*]', '_', filename)
    filename = filename.strip('. ')
    if len(filename) > 200:
        filename = filename[:200]
    return filename


def validate_url(url: str) -> bool:
    """Validate URL format"""
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain
        r'localhost|'  # localhost
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # or IP
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    return url_pattern.match(url) is not None


def extract_json_from_text(text: str) -> str:
    """Extract JSON from text that may contain markdown or other content"""
    text = re.sub(r'```json\s*', '', text)
    text = re.sub(r'```\s*', '', text)
    
    json_match = re.search(r'(\{.*\}|\[.*\])', text, re.DOTALL)
    if json_match:
        return json_match.group(1)
    
    return text


if __name__ == "__main__":
    test_case = {
        "id": "TC-TEST-001",
        "endpoint": "/api/v1/test",
        "method": "GET",
        "title": "Test case",
        "expected": {"status": 200},
        "priority": "High"
    }
    
    is_valid, errors = validate_test_case_schema(test_case)
    print(f"Valid: {is_valid}")
    if errors:
        print(f"Errors: {errors}")
