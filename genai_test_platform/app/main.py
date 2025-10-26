"""
FastAPI Backend - Main API for GenAI Test Platform
"""
import os
import json
import yaml
import subprocess
from pathlib import Path
from typing import Optional, List, Dict
from datetime import datetime

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from dotenv import load_dotenv

from app.agents.devops_ingestor import DevOpsIngestor
from app.agents.test_case_agent import TestCaseAgent
from app.agents.script_generator import ScriptGenerator
from app.agents.contract_builder import ContractBuilder
from app.agents.reporter_agent import ReporterAgent
from app.utils.rag_retriever import RAGRetriever
from app.utils.validators import validate_test_case_schema, validate_openapi_spec
from app.utils.logger import setup_logger

load_dotenv()

logger = setup_logger("api", "storage/logs/api.log")

app = FastAPI(
    title="GenAI Test Automation Platform",
    description="AI-powered backend test generation and execution platform",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class AppState:
    def __init__(self):
        self.rag_retriever = RAGRetriever()
        self.devops_ingestor = DevOpsIngestor()
        self.test_case_agent = TestCaseAgent()
        self.script_generator = ScriptGenerator()
        self.contract_builder = ContractBuilder()
        self.reporter_agent = ReporterAgent()
        
        self.current_openapi_spec = None
        self.current_test_cases = []
        self.ingested_repos = []

state = AppState()

class IngestRequest(BaseModel):
    repo_url: str
    
class GenerateTestsRequest(BaseModel):
    query: Optional[str] = "Generate comprehensive backend test cases"
    top_k: int = 10
    additional_context: Optional[str] = None

class GenerateScriptsRequest(BaseModel):
    test_case_ids: Optional[List[str]] = None
    base_url: str = "http://localhost:9000"
    group_by: str = "single"  # single, endpoint, batch

class RunTestsRequest(BaseModel):
    test_file: Optional[str] = None
    pytest_args: Optional[str] = "-v"

class ValidateTestsRequest(BaseModel):
    test_cases: List[Dict]



@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "GenAI Test Automation Platform API",
        "version": "1.0.0",
        "endpoints": {
            "ingest": "/ingest",
            "upload_openapi": "/upload/openapi",
            "upload_prd": "/upload/prd",
            "generate_tests": "/generate/tests",
            "generate_scripts": "/generate/scripts",
            "validate_tests": "/validate/tests",
            "run_tests": "/run",
            "report": "/report",
            "status": "/status"
        }
    }

@app.post("/ingest")
async def ingest_repository(request: IngestRequest):
    """Ingest repository data from GitHub"""
    try:
        logger.info(f"Ingesting repository: {request.repo_url}")
        
        summary = state.devops_ingestor.ingest_repository(request.repo_url)
        
        if "error" in summary:
            raise HTTPException(status_code=400, detail=summary["error"])
        
        owner, repo = state.devops_ingestor.parse_repo_url(request.repo_url)
        repo_data = state.devops_ingestor.get_ingested_data(owner, repo)
        
        if repo_data:
            state.rag_retriever.add_from_repo_data(repo_data)
            state.rag_retriever.save_index(f"{owner}_{repo}")
            
            state.ingested_repos.append(summary)
        
        logger.info(f"✓ Repository ingested: {summary['repo']}")
        
        return {
            "status": "success",
            "summary": summary,
            "message": f"Ingested {summary['test_files_count']} test files"
        }
        
    except Exception as e:
        logger.error(f"Error ingesting repository: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload/openapi")
async def upload_openapi(file: UploadFile = File(...)):
    """Upload OpenAPI specification"""
    try:
        logger.info(f"Uploading OpenAPI spec: {file.filename}")
        
        content = await file.read()
        
        if file.filename.endswith('.json'):
            spec = json.loads(content)
        elif file.filename.endswith(('.yaml', '.yml')):
            spec = yaml.safe_load(content)
        else:
            raise HTTPException(status_code=400, detail="File must be .json, .yaml, or .yml")
        
        is_valid, errors = validate_openapi_spec(spec)
        if not is_valid:
            return {
                "status": "warning",
                "message": "OpenAPI spec has validation issues",
                "errors": errors,
                "spec_loaded": True
            }
        
        state.current_openapi_spec = spec
        
        state.rag_retriever.add_from_openapi(spec)
        
        state.contract_builder.set_spec(spec)
        
        spec_file = Path("storage/synthetic_data/uploaded_openapi.json")
        spec_file.parent.mkdir(parents=True, exist_ok=True)
        with open(spec_file, "w") as f:
            json.dump(spec, f, indent=2)
        
        logger.info("✓ OpenAPI spec uploaded and processed")
        
        return {
            "status": "success",
            "message": "OpenAPI spec uploaded successfully",
            "endpoints_count": len(spec.get("paths", {})),
            "schemas_count": len(spec.get("components", {}).get("schemas", {}))
        }
        
    except Exception as e:
        logger.error(f"Error uploading OpenAPI spec: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/upload/prd")
async def upload_prd(file: UploadFile = File(...)):
    """Upload PRD or requirements document"""
    try:
        logger.info(f"Uploading PRD: {file.filename}")
        
        content = await file.read()
        text = content.decode('utf-8', errors='ignore')
        
        state.rag_retriever.add_from_prd(text)
        
        prd_file = Path("storage/synthetic_data/uploaded_prd.txt")
        prd_file.parent.mkdir(parents=True, exist_ok=True)
        with open(prd_file, "w") as f:
            f.write(text)
        
        logger.info("✓ PRD uploaded and processed")
        
        return {
            "status": "success",
            "message": "PRD uploaded successfully",
            "size": len(text)
        }
        
    except Exception as e:
        logger.error(f"Error uploading PRD: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate/tests")
async def generate_tests(request: GenerateTestsRequest):
    """Generate test cases using AI"""
    try:
        logger.info("Generating test cases with AI")
        
        retrieved_chunks = state.rag_retriever.retrieve(request.query, top_k=request.top_k)
        
        logger.info(f"Retrieved {len(retrieved_chunks)} relevant chunks")
        
        test_cases = state.test_case_agent.generate_with_fallback(
            retrieved_chunks,
            state.current_openapi_spec,
            request.additional_context
        )
        
        validation_result = state.contract_builder.validate_test_cases(test_cases)
        
        state.current_test_cases = validation_result["valid_cases"]
        
        output_file = Path("storage/outputs/generated_test_cases.json")
        output_file.parent.mkdir(parents=True, exist_ok=True)
        with open(output_file, "w") as f:
            json.dump({
                "generated_at": datetime.now().isoformat(),
                "test_cases": test_cases,
                "validation": validation_result
            }, f, indent=2)
        
        logger.info(f"✓ Generated {len(test_cases)} test cases ({validation_result['valid']} valid)")
        
        return {
            "status": "success",
            "test_cases": test_cases,
            "validation": {
                "total": validation_result["total"],
                "valid": validation_result["valid"],
                "invalid": validation_result["invalid"]
            },
            "invalid_cases": validation_result["invalid_cases"]
        }
        
    except Exception as e:
        logger.error(f"Error generating tests: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/generate/scripts")
async def generate_scripts(request: GenerateScriptsRequest):
    """Generate pytest scripts from test cases"""
    try:
        logger.info("Generating pytest scripts")
        
        if request.test_case_ids:
            test_cases = [tc for tc in state.current_test_cases if tc["id"] in request.test_case_ids]
        else:
            test_cases = state.current_test_cases
        
        if not test_cases:
            raise HTTPException(status_code=400, detail="No test cases available")
        
        test_cases = state.script_generator.add_payload_to_test_cases(test_cases)
        
        if request.group_by == "endpoint":
            output_files = state.script_generator.generate_by_endpoint(test_cases, request.base_url)
        elif request.group_by == "batch":
            output_files = state.script_generator.generate_multiple_scripts(test_cases, request.base_url)
        else:
            output_file = state.script_generator.generate_pytest_script(test_cases, request.base_url)
            output_files = [output_file]
        
        logger.info(f"✓ Generated {len(output_files)} pytest script(s)")
        
        return {
            "status": "success",
            "message": f"Generated {len(output_files)} pytest script(s)",
            "files": output_files,
            "test_count": len(test_cases)
        }
        
    except Exception as e:
        logger.error(f"Error generating scripts: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/validate/tests")
async def validate_tests(request: ValidateTestsRequest):
    """Validate test cases"""
    try:
        logger.info(f"Validating {len(request.test_cases)} test cases")
        
        validation_result = state.contract_builder.validate_test_cases(request.test_cases)
        
        return {
            "status": "success",
            "validation": validation_result
        }
        
    except Exception as e:
        logger.error(f"Error validating tests: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/run")
async def run_tests(request: RunTestsRequest):
    """Execute pytest tests"""
    try:
        logger.info("Running pytest tests")
        
        if request.test_file:
            test_file = request.test_file
        else:
            test_file = "tests/generated/test_generated.py"
        
        if not Path(test_file).exists():
            raise HTTPException(status_code=404, detail=f"Test file not found: {test_file}")
        
        pytest_cmd = f"pytest {test_file} {request.pytest_args} --json-report --json-report-file=storage/outputs/pytest_report.json"
        
        logger.info(f"Executing: {pytest_cmd}")
        
        result = subprocess.run(
            pytest_cmd,
            shell=True,
            capture_output=True,
            text=True,
            cwd=Path.cwd()
        )
        
        report_file = Path("storage/outputs/pytest_report.json")
        if report_file.exists():
            with open(report_file, "r") as f:
                pytest_report = json.load(f)
            
            test_results = pytest_report.get("tests", [])
            
            report = state.reporter_agent.generate_report(test_results, {
                "test_file": test_file,
                "pytest_args": request.pytest_args
            })
            
            logger.info(f"✓ Tests executed: {report['results']['summary']}")
            
            return {
                "status": "success",
                "report": report,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "return_code": result.returncode
            }
        else:
            return {
                "status": "completed",
                "message": "Tests executed but JSON report not available",
                "stdout": result.stdout,
                "stderr": result.stderr,
                "return_code": result.returncode
            }
        
    except Exception as e:
        logger.error(f"Error running tests: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/report")
async def get_report():
    """Get latest test report"""
    try:
        report_file = Path("storage/outputs/latest_run_results.json")
        
        if not report_file.exists():
            return {
                "status": "no_data",
                "message": "No test reports available"
            }
        
        with open(report_file, "r") as f:
            report = json.load(f)
        
        return {
            "status": "success",
            "report": report
        }
        
    except Exception as e:
        logger.error(f"Error getting report: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/report/trends")
async def get_trends():
    """Get historical trends"""
    try:
        reports = state.reporter_agent.get_historical_reports(limit=10)
        
        if not reports:
            return {
                "status": "no_data",
                "message": "No historical reports available"
            }
        
        trends = state.reporter_agent.analyze_trends(reports)
        flaky_tests = state.reporter_agent.identify_flaky_tests(reports)
        top_failures = state.reporter_agent.get_top_failures(reports)
        
        return {
            "status": "success",
            "trends": trends,
            "flaky_tests": flaky_tests,
            "top_failures": top_failures
        }
        
    except Exception as e:
        logger.error(f"Error getting trends: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/status")
async def get_status():
    """Get platform status"""
    try:
        ollama_status = "disconnected"
        try:
            import requests
            response = requests.get(f"{os.getenv('OLLAMA_BASE_URL', 'http://localhost:11434')}/api/tags", timeout=2)
            if response.status_code == 200:
                ollama_status = "connected"
        except:
            pass
        
        return {
            "status": "operational",
            "components": {
                "ollama": ollama_status,
                "rag_retriever": {
                    "documents": len(state.rag_retriever.documents),
                    "embeddings": state.rag_retriever.embeddings is not None
                },
                "openapi_spec": state.current_openapi_spec is not None,
                "test_cases": len(state.current_test_cases),
                "ingested_repos": len(state.ingested_repos)
            },
            "ingested_repos": state.ingested_repos
        }
        
    except Exception as e:
        logger.error(f"Error getting status: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
