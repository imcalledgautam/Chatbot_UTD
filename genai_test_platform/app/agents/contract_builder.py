"""
Contract Builder - Validates test cases against OpenAPI spec
"""
from typing import Dict, List, Optional, Tuple


class ContractBuilder:
    """Validates test cases against OpenAPI specification"""
    
    def __init__(self, openapi_spec: Optional[Dict] = None):
        self.openapi_spec = openapi_spec or {}
        self.paths = self.openapi_spec.get("paths", {})
        self.components = self.openapi_spec.get("components", {})
        self.schemas = self.components.get("schemas", {})
    
    def set_spec(self, openapi_spec: Dict):
        """Set or update the OpenAPI specification"""
        self.openapi_spec = openapi_spec
        self.paths = self.openapi_spec.get("paths", {})
        self.components = self.openapi_spec.get("components", {})
        self.schemas = self.components.get("schemas", {})
    
    def validate_endpoint(self, endpoint: str, method: str) -> Tuple[bool, str]:
        """Validate if endpoint and method exist in spec"""
        if not self.paths:
            return True, "No OpenAPI spec provided, skipping validation"
        
        method = method.lower()
        
        if endpoint not in self.paths:
            return False, f"Endpoint {endpoint} not found in OpenAPI spec"
        
        if method not in self.paths[endpoint]:
            available_methods = list(self.paths[endpoint].keys())
            return False, f"Method {method.upper()} not allowed for {endpoint}. Available: {available_methods}"
        
        return True, "Valid endpoint and method"
    
    def validate_status_code(self, endpoint: str, method: str, status_code: int) -> Tuple[bool, str]:
        """Validate if status code is defined in spec for endpoint"""
        if not self.paths:
            return True, "No OpenAPI spec provided, skipping validation"
        
        method = method.lower()
        
        if endpoint not in self.paths or method not in self.paths[endpoint]:
            return True, "Endpoint/method not in spec, skipping status validation"
        
        responses = self.paths[endpoint][method].get("responses", {})
        
        status_str = str(status_code)
        if status_str not in responses:
            available_codes = list(responses.keys())
            return False, f"Status {status_code} not defined for {method.upper()} {endpoint}. Available: {available_codes}"
        
        return True, f"Valid status code {status_code}"
    
    def get_endpoint_info(self, endpoint: str, method: str) -> Optional[Dict]:
        """Get detailed information about an endpoint"""
        if not self.paths:
            return None
        
        method = method.lower()
        
        if endpoint in self.paths and method in self.paths[endpoint]:
            return self.paths[endpoint][method]
        
        return None
    
    def validate_test_case(self, test_case: Dict) -> Tuple[bool, List[str]]:
        """
        Validate a complete test case
        Returns (is_valid, list_of_issues)
        """
        issues = []
        
        required_fields = ["id", "endpoint", "method", "title", "expected"]
        for field in required_fields:
            if field not in test_case:
                issues.append(f"Missing required field: {field}")
        
        if issues:
            return False, issues
        
        endpoint = test_case.get("endpoint")
        method = test_case.get("method")
        
        is_valid, message = self.validate_endpoint(endpoint, method)
        if not is_valid:
            issues.append(message)
        
        expected = test_case.get("expected", {})
        status = expected.get("status")
        
        if status:
            is_valid, message = self.validate_status_code(endpoint, method, status)
            if not is_valid:
                issues.append(message)
        
        priority = test_case.get("priority")
        if priority and priority not in ["High", "Medium", "Low"]:
            issues.append(f"Invalid priority: {priority}. Must be High, Medium, or Low")
        
        valid_methods = ["GET", "POST", "PUT", "DELETE", "PATCH", "HEAD", "OPTIONS"]
        if method and method.upper() not in valid_methods:
            issues.append(f"Invalid HTTP method: {method}")
        
        return len(issues) == 0, issues
    
    def validate_test_cases(self, test_cases: List[Dict]) -> Dict:
        """
        Validate multiple test cases
        Returns summary with valid and invalid cases
        """
        valid_cases = []
        invalid_cases = []
        
        for test_case in test_cases:
            is_valid, issues = self.validate_test_case(test_case)
            
            if is_valid:
                valid_cases.append(test_case)
            else:
                invalid_cases.append({
                    "test_case": test_case,
                    "issues": issues
                })
        
        return {
            "total": len(test_cases),
            "valid": len(valid_cases),
            "invalid": len(invalid_cases),
            "valid_cases": valid_cases,
            "invalid_cases": invalid_cases
        }
    
    def generate_contract_tests(self) -> List[Dict]:
        """Generate basic contract tests from OpenAPI spec"""
        contract_tests = []
        
        if not self.paths:
            return contract_tests
        
        test_id = 1
        
        for endpoint, methods in self.paths.items():
            for method, details in methods.items():
                responses = details.get("responses", {})
                success_codes = [int(code) for code in responses.keys() if code.startswith("2")]
                
                if success_codes:
                    status = success_codes[0]
                else:
                    status = 200
                
                test_case = {
                    "id": f"TC-CONTRACT-{test_id:03d}",
                    "endpoint": endpoint,
                    "method": method.upper(),
                    "title": f"Contract test: {method.upper()} {endpoint}",
                    "preconditions": ["API is accessible"],
                    "steps": [
                        f"Send {method.upper()} request to {endpoint}",
                        "Verify response matches OpenAPI schema"
                    ],
                    "expected": {
                        "status": status,
                        "json_asserts": ["$"]
                    },
                    "priority": "High",
                    "tags": ["contract", "schema"]
                }
                
                contract_tests.append(test_case)
                test_id += 1
        
        return contract_tests


if __name__ == "__main__":
    sample_spec = {
        "paths": {
            "/api/v1/users": {
                "get": {
                    "summary": "List users",
                    "responses": {
                        "200": {"description": "Success"}
                    }
                },
                "post": {
                    "summary": "Create user",
                    "responses": {
                        "201": {"description": "Created"},
                        "400": {"description": "Bad request"}
                    }
                }
            }
        }
    }
    
    builder = ContractBuilder(sample_spec)
    
    test_case = {
        "id": "TC-001",
        "endpoint": "/api/v1/users",
        "method": "GET",
        "title": "List users",
        "expected": {"status": 200},
        "priority": "High"
    }
    
    is_valid, issues = builder.validate_test_case(test_case)
    print(f"Valid: {is_valid}")
    if issues:
        print(f"Issues: {issues}")
    
    contract_tests = builder.generate_contract_tests()
    print(f"\nGenerated {len(contract_tests)} contract tests")
