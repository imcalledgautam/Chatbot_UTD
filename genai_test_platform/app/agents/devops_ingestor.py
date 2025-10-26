"""
DevOps API Ingestor - Fetches repository data from GitHub API
"""
import os
import json
import base64
import requests
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime


class DevOpsIngestor:
    """Ingests repository data from GitHub API"""
    
    def __init__(self, github_token: Optional[str] = None):
        self.github_token = github_token or os.getenv("GITHUB_TOKEN")
        self.base_url = "https://api.github.com"
        self.headers = {
            "Accept": "application/vnd.github.v3+json",
        }
        if self.github_token and self.github_token != "your_github_token_here":
            self.headers["Authorization"] = f"token {self.github_token}"
        
        self.storage_path = Path("storage/devops_ingest")
        self.storage_path.mkdir(parents=True, exist_ok=True)
    
    def parse_repo_url(self, repo_url: str) -> tuple:
        """Extract owner and repo name from GitHub URL"""
        repo_url = repo_url.rstrip("/")
        if "github.com" in repo_url:
            parts = repo_url.split("github.com/")[-1].split("/")
            owner = parts[0]
            repo = parts[1].replace(".git", "")
            return owner, repo
        else:
            parts = repo_url.split("/")
            return parts[0], parts[1]
    
    def fetch_readme(self, owner: str, repo: str) -> Optional[str]:
        """Fetch README.md content"""
        try:
            url = f"{self.base_url}/repos/{owner}/{repo}/readme"
            response = requests.get(url, headers=self.headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                content = base64.b64decode(data["content"]).decode("utf-8")
                return content
            return None
        except Exception as e:
            print(f"Error fetching README: {e}")
            return None
    
    def fetch_directory_contents(self, owner: str, repo: str, path: str) -> List[Dict]:
        """Fetch contents of a directory"""
        try:
            url = f"{self.base_url}/repos/{owner}/{repo}/contents/{path}"
            response = requests.get(url, headers=self.headers, timeout=10)
            
            if response.status_code == 200:
                return response.json()
            return []
        except Exception as e:
            print(f"Error fetching directory {path}: {e}")
            return []
    
    def fetch_file_content(self, owner: str, repo: str, path: str) -> Optional[str]:
        """Fetch content of a specific file"""
        try:
            url = f"{self.base_url}/repos/{owner}/{repo}/contents/{path}"
            response = requests.get(url, headers=self.headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                if data.get("type") == "file":
                    content = base64.b64decode(data["content"]).decode("utf-8", errors="ignore")
                    return content
            return None
        except Exception as e:
            print(f"Error fetching file {path}: {e}")
            return None
    
    def fetch_tests_folder(self, owner: str, repo: str) -> Dict[str, str]:
        """Fetch all test files from /tests/ folder"""
        test_files = {}
        
        test_dirs = ["tests", "test", "__tests__", "spec"]
        
        for test_dir in test_dirs:
            contents = self.fetch_directory_contents(owner, repo, test_dir)
            
            for item in contents:
                if item["type"] == "file" and (
                    item["name"].endswith(".py") or
                    item["name"].endswith(".js") or
                    item["name"].endswith(".ts") or
                    item["name"].endswith(".java")
                ):
                    file_content = self.fetch_file_content(owner, repo, item["path"])
                    if file_content:
                        test_files[item["path"]] = file_content
        
        return test_files
    
    def fetch_src_structure(self, owner: str, repo: str) -> Dict[str, List[str]]:
        """Fetch source code structure (file names and docstrings)"""
        src_structure = {}
        
        src_dirs = ["src", "lib", "app", "source"]
        
        for src_dir in src_dirs:
            contents = self.fetch_directory_contents(owner, repo, src_dir)
            
            files = []
            for item in contents:
                if item["type"] == "file":
                    files.append(item["name"])
            
            if files:
                src_structure[src_dir] = files
        
        return src_structure
    
    def fetch_ci_logs(self, owner: str, repo: str, limit: int = 5) -> List[Dict]:
        """Fetch recent CI/CD workflow runs"""
        try:
            url = f"{self.base_url}/repos/{owner}/{repo}/actions/runs"
            params = {"per_page": limit}
            response = requests.get(url, headers=self.headers, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                runs = []
                
                for run in data.get("workflow_runs", [])[:limit]:
                    runs.append({
                        "id": run["id"],
                        "name": run["name"],
                        "status": run["status"],
                        "conclusion": run["conclusion"],
                        "created_at": run["created_at"],
                        "updated_at": run["updated_at"]
                    })
                
                return runs
            return []
        except Exception as e:
            print(f"Error fetching CI logs: {e}")
            return []
    
    def fetch_repo_metadata(self, owner: str, repo: str) -> Dict:
        """Fetch repository metadata"""
        try:
            url = f"{self.base_url}/repos/{owner}/{repo}"
            response = requests.get(url, headers=self.headers, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                return {
                    "name": data["name"],
                    "full_name": data["full_name"],
                    "description": data.get("description", ""),
                    "language": data.get("language", ""),
                    "topics": data.get("topics", []),
                    "created_at": data["created_at"],
                    "updated_at": data["updated_at"],
                    "stars": data["stargazers_count"],
                    "forks": data["forks_count"]
                }
            return {}
        except Exception as e:
            print(f"Error fetching repo metadata: {e}")
            return {}
    
    def ingest_repository(self, repo_url: str) -> Dict:
        """
        Main method to ingest all repository data
        Returns summary of ingested data
        """
        try:
            owner, repo = self.parse_repo_url(repo_url)
            print(f"Ingesting repository: {owner}/{repo}")
            
            repo_storage = self.storage_path / f"{owner}_{repo}"
            repo_storage.mkdir(parents=True, exist_ok=True)
            
            metadata = self.fetch_repo_metadata(owner, repo)
            readme = self.fetch_readme(owner, repo)
            test_files = self.fetch_tests_folder(owner, repo)
            src_structure = self.fetch_src_structure(owner, repo)
            ci_logs = self.fetch_ci_logs(owner, repo)
            
            ingested_data = {
                "repo_url": repo_url,
                "owner": owner,
                "repo": repo,
                "ingested_at": datetime.now().isoformat(),
                "metadata": metadata,
                "readme": readme,
                "test_files": test_files,
                "src_structure": src_structure,
                "ci_logs": ci_logs
            }
            
            output_file = repo_storage / "ingested_data.json"
            with open(output_file, "w") as f:
                json.dump(ingested_data, f, indent=2)
            
            summary = {
                "repo": f"{owner}/{repo}",
                "storage_path": str(repo_storage),
                "readme_found": readme is not None,
                "test_files_count": len(test_files),
                "test_files": list(test_files.keys()),
                "src_directories": list(src_structure.keys()),
                "ci_runs_count": len(ci_logs),
                "metadata": metadata
            }
            
            print(f"✓ Ingestion complete: {len(test_files)} test files, {len(src_structure)} src directories")
            
            return summary
            
        except Exception as e:
            print(f"Error during ingestion: {e}")
            return {
                "error": str(e),
                "repo_url": repo_url
            }
    
    def get_ingested_data(self, owner: str, repo: str) -> Optional[Dict]:
        """Retrieve previously ingested data"""
        repo_storage = self.storage_path / f"{owner}_{repo}"
        data_file = repo_storage / "ingested_data.json"
        
        if data_file.exists():
            with open(data_file, "r") as f:
                return json.load(f)
        return None


if __name__ == "__main__":
    ingestor = DevOpsIngestor()
    
    test_repo = "imcalledgautam/Chatbot_UTD"
    summary = ingestor.ingest_repository(test_repo)
    
    print("\n=== Ingestion Summary ===")
    print(json.dumps(summary, indent=2))
