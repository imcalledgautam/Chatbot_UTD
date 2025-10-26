"""
Script Generator - Converts test cases to pytest scripts using Jinja2
"""
import os
from pathlib import Path
from typing import List, Dict
from datetime import datetime
from jinja2 import Environment, FileSystemLoader


class ScriptGenerator:
    """Generates pytest scripts from test case JSON"""
    
    def __init__(self, template_dir: str = "app/templates", output_dir: str = "tests/generated"):
        self.template_dir = Path(template_dir)
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        self.env = Environment(
            loader=FileSystemLoader(str(self.template_dir)),
            trim_blocks=True,
            lstrip_blocks=True
        )
    
    def sanitize_id(self, test_id: str) -> str:
        """Sanitize test ID for use in function names"""
        return test_id.replace("-", "_").replace(".", "_").lower()
    
    def generate_pytest_script(
        self,
        test_cases: List[Dict],
        base_url: str = "http://localhost:9000",
        output_filename: str = "test_generated.py"
    ) -> str:
        """Generate pytest script from test cases"""
        
        template = self.env.get_template("pytest_api_test.j2")
        
        context = {
            "test_cases": test_cases,
            "base_url": base_url,
            "timestamp": datetime.now().isoformat()
        }
        
        script_content = template.render(**context)
        
        output_path = self.output_dir / output_filename
        with open(output_path, "w") as f:
            f.write(script_content)
        
        print(f"✓ Generated pytest script: {output_path}")
        print(f"  - {len(test_cases)} test cases")
        
        return str(output_path)
    
    def generate_multiple_scripts(
        self,
        test_cases: List[Dict],
        base_url: str = "http://localhost:9000",
        tests_per_file: int = 10
    ) -> List[str]:
        """Generate multiple pytest scripts (split by number of tests)"""
        
        output_files = []
        
        for i in range(0, len(test_cases), tests_per_file):
            batch = test_cases[i:i + tests_per_file]
            batch_num = (i // tests_per_file) + 1
            filename = f"test_generated_batch_{batch_num}.py"
            
            output_file = self.generate_pytest_script(
                batch,
                base_url=base_url,
                output_filename=filename
            )
            output_files.append(output_file)
        
        return output_files
    
    def generate_by_endpoint(
        self,
        test_cases: List[Dict],
        base_url: str = "http://localhost:9000"
    ) -> List[str]:
        """Generate pytest scripts grouped by endpoint"""
        
        endpoint_groups = {}
        for test_case in test_cases:
            endpoint = test_case.get("endpoint", "/unknown")
            endpoint_name = endpoint.replace("/", "_").replace("{", "").replace("}", "").strip("_")
            
            if endpoint_name not in endpoint_groups:
                endpoint_groups[endpoint_name] = []
            endpoint_groups[endpoint_name].append(test_case)
        
        output_files = []
        for endpoint_name, cases in endpoint_groups.items():
            filename = f"test_{endpoint_name}.py"
            
            output_file = self.generate_pytest_script(
                cases,
                base_url=base_url,
                output_filename=filename
            )
            output_files.append(output_file)
        
        return output_files
    
    def add_payload_to_test_cases(self, test_cases: List[Dict]) -> List[Dict]:
        """Add default payloads to test cases based on method"""
        
        for test_case in test_cases:
            if "payload" not in test_case:
                method = test_case.get("method", "GET")
                
                if method in ["POST", "PUT", "PATCH"]:
                    endpoint = test_case.get("endpoint", "")
                    
                    if "transfer" in endpoint.lower():
                        test_case["payload"] = {
                            "from_account": "ACC001",
                            "to_account": "ACC002",
                            "amount": 100.00
                        }
                    elif "user" in endpoint.lower():
                        test_case["payload"] = {
                            "username": "testuser",
                            "email": "test@example.com"
                        }
                    else:
                        test_case["payload"] = {
                            "data": "test_data"
                        }
        
        return test_cases


if __name__ == "__main__":
    generator = ScriptGenerator()
    
    sample_tests = [
        {
            "id": "TC-TEST-001",
            "endpoint": "/api/v1/health",
            "method": "GET",
            "title": "Health check returns 200",
            "preconditions": ["API is running"],
            "steps": ["GET /api/v1/health", "Verify 200 OK"],
            "expected": {
                "status": 200,
                "json_asserts": ["status", "status == 'healthy'"]
            },
            "priority": "High",
            "tags": ["functional", "health"]
        },
        {
            "id": "TC-TEST-002",
            "endpoint": "/api/v1/users",
            "method": "POST",
            "title": "Create user with valid data",
            "preconditions": ["Admin authenticated"],
            "steps": ["POST /api/v1/users with valid data", "Verify 201 Created"],
            "expected": {
                "status": 201,
                "json_asserts": ["id", "username"]
            },
            "priority": "High",
            "tags": ["functional", "users"],
            "payload": {
                "username": "newuser",
                "email": "newuser@example.com"
            }
        }
    ]
    
    output_file = generator.generate_pytest_script(sample_tests)
    print(f"\n✓ Test script generated: {output_file}")
