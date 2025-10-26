"""
Test Case Agent - Generates test cases using Mistral 7B via Ollama
"""
import os
import json
import requests
from typing import List, Dict, Optional
from pathlib import Path


class TestCaseAgent:
    """Generates backend test cases using LLM (Mistral via Ollama)"""
    
    def __init__(self, ollama_url: Optional[str] = None, model: Optional[str] = None):
        self.ollama_url = ollama_url or os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
        self.model = model or os.getenv("OLLAMA_MODEL", "mistral:7b")
        
        self.system_prompt = """You are a senior backend QA engineer for a financial platform.
Your task is to generate comprehensive backend test cases based on the provided context.

Output ONLY valid JSON following this exact schema:
{
  "test_cases": [
    {
      "id": "TC-XXX-001",
      "endpoint": "/api/v1/endpoint",
      "method": "POST",
      "title": "Brief test description",
      "preconditions": ["List of preconditions"],
      "steps": ["Step 1", "Step 2"],
      "expected": {
        "status": 200,
        "json_asserts": ["$.field", "$.status == 'value'"]
      },
      "priority": "High|Medium|Low",
      "tags": ["functional", "positive"]
    }
  ]
}

Generate 5-10 test cases covering:
- Functional tests (positive and negative scenarios)
- Contract tests (schema validation)
- Edge cases
- Error handling

Ensure all endpoints exist in the provided API spec and align with business rules."""
    
    def call_ollama(self, prompt: str, temperature: float = 0.7) -> str:
        """Call Ollama API"""
        try:
            url = f"{self.ollama_url}/api/generate"
            
            payload = {
                "model": self.model,
                "prompt": prompt,
                "stream": False,
                "temperature": temperature,
                "options": {
                    "num_predict": 4000
                }
            }
            
            response = requests.post(url, json=payload, timeout=120)
            
            if response.status_code == 200:
                result = response.json()
                return result.get("response", "")
            else:
                print(f"Ollama API error: {response.status_code}")
                return ""
                
        except requests.exceptions.ConnectionError:
            print(f"Cannot connect to Ollama at {self.ollama_url}")
            print("Please ensure Ollama is running: ollama serve")
            return ""
        except Exception as e:
            print(f"Error calling Ollama: {e}")
            return ""
    
    def build_context(self, retrieved_chunks: List[Dict], openapi_spec: Optional[Dict] = None) -> str:
        """Build context from retrieved RAG chunks and OpenAPI spec"""
        context = "=== CONTEXT ===\n\n"
        
        if retrieved_chunks:
            context += "## Repository & Documentation Context:\n\n"
            for i, chunk in enumerate(retrieved_chunks):
                source = chunk.get("metadata", {}).get("source", "unknown")
                doc = chunk.get("document", "")
                context += f"[{i+1}] Source: {source}\n{doc}\n\n"
        
        if openapi_spec:
            context += "\n## API Specification:\n\n"
            
            if "paths" in openapi_spec:
                context += "### Available Endpoints:\n"
                for path, methods in openapi_spec["paths"].items():
                    for method in methods.keys():
                        context += f"- {method.upper()} {path}\n"
                context += "\n"
            
            spec_json = json.dumps(openapi_spec, indent=2)
            if len(spec_json) > 3000:
                spec_json = spec_json[:3000] + "\n... (truncated)"
            context += f"```json\n{spec_json}\n```\n\n"
        
        return context
    
    def generate_test_cases(
        self,
        retrieved_chunks: List[Dict],
        openapi_spec: Optional[Dict] = None,
        additional_context: Optional[str] = None
    ) -> List[Dict]:
        """Generate test cases using LLM"""
        
        context = self.build_context(retrieved_chunks, openapi_spec)
        
        if additional_context:
            context += f"\n## Additional Context:\n{additional_context}\n\n"
        
        full_prompt = f"{self.system_prompt}\n\n{context}\n\nGenerate test cases now. Output ONLY the JSON, no other text:"
        
        print("Generating test cases with Mistral 7B...")
        
        response = self.call_ollama(full_prompt)
        
        if not response:
            print("No response from LLM")
            return []
        
        try:
            response = response.strip()
            
            if response.startswith("```"):
                lines = response.split("\n")
                response = "\n".join(lines[1:-1]) if len(lines) > 2 else response
                response = response.replace("```json", "").replace("```", "")
            
            result = json.loads(response)
            
            if "test_cases" in result:
                test_cases = result["test_cases"]
                print(f"✓ Generated {len(test_cases)} test cases")
                return test_cases
            else:
                print("Response does not contain 'test_cases' key")
                return []
                
        except json.JSONDecodeError as e:
            print(f"Failed to parse JSON response: {e}")
            print(f"Response preview: {response[:500]}")
            
            try:
                start = response.find("[")
                end = response.rfind("]") + 1
                if start != -1 and end > start:
                    array_str = response[start:end]
                    test_cases = json.loads(array_str)
                    print(f"✓ Salvaged {len(test_cases)} test cases from partial JSON")
                    return test_cases
            except:
                pass
            
            return []
    
    def generate_with_fallback(
        self,
        retrieved_chunks: List[Dict],
        openapi_spec: Optional[Dict] = None,
        additional_context: Optional[str] = None
    ) -> List[Dict]:
        """Generate test cases with fallback to synthetic data if Ollama unavailable"""
        
        test_cases = self.generate_test_cases(retrieved_chunks, openapi_spec, additional_context)
        
        if not test_cases:
            print("LLM generation failed, using fallback synthetic test cases")
            test_cases = self._generate_fallback_tests(openapi_spec)
        
        return test_cases
    
    def _generate_fallback_tests(self, openapi_spec: Optional[Dict] = None) -> List[Dict]:
        """Generate basic fallback test cases when LLM is unavailable"""
        fallback_tests = []
        
        if openapi_spec and "paths" in openapi_spec:
            for path, methods in list(openapi_spec["paths"].items())[:5]:  # Limit to 5
                for method in methods.keys():
                    test_id = f"TC-FALLBACK-{len(fallback_tests)+1:03d}"
                    
                    fallback_tests.append({
                        "id": test_id,
                        "endpoint": path,
                        "method": method.upper(),
                        "title": f"Test {method.upper()} {path} - basic validation",
                        "preconditions": ["API is accessible"],
                        "steps": [
                            f"Send {method.upper()} request to {path}",
                            "Verify response status code",
                            "Verify response schema"
                        ],
                        "expected": {
                            "status": 200,
                            "json_asserts": ["$.data"]
                        },
                        "priority": "Medium",
                        "tags": ["functional", "fallback"]
                    })
        else:
            fallback_tests = [
                {
                    "id": "TC-FALLBACK-001",
                    "endpoint": "/api/v1/health",
                    "method": "GET",
                    "title": "Health check endpoint returns 200",
                    "preconditions": ["API is running"],
                    "steps": ["GET /api/v1/health", "Verify 200 OK"],
                    "expected": {"status": 200, "json_asserts": ["$.status == 'healthy'"]},
                    "priority": "High",
                    "tags": ["functional", "health"]
                },
                {
                    "id": "TC-FALLBACK-002",
                    "endpoint": "/api/v1/users",
                    "method": "GET",
                    "title": "List users returns valid response",
                    "preconditions": ["User authenticated"],
                    "steps": ["GET /api/v1/users", "Verify 200 OK", "Verify response is array"],
                    "expected": {"status": 200, "json_asserts": ["$.users"]},
                    "priority": "High",
                    "tags": ["functional", "users"]
                }
            ]
        
        return fallback_tests


if __name__ == "__main__":
    agent = TestCaseAgent()
    
    sample_chunks = [
        {
            "document": "The API supports user authentication via JWT tokens",
            "metadata": {"source": "readme"}
        },
        {
            "document": "POST /api/v1/transfers creates a new transfer between accounts",
            "metadata": {"source": "openapi"}
        }
    ]
    
    sample_spec = {
        "paths": {
            "/api/v1/transfers": {
                "post": {
                    "summary": "Create transfer",
                    "responses": {"201": {"description": "Created"}}
                }
            }
        }
    }
    
    test_cases = agent.generate_with_fallback(sample_chunks, sample_spec)
    
    print("\n=== Generated Test Cases ===")
    print(json.dumps(test_cases, indent=2))
