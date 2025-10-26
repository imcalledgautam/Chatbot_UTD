"""
RAG Retriever - Uses sentence-transformers for semantic search
"""
import os
import json
import pickle
from pathlib import Path
from typing import List, Dict, Optional
import numpy as np
from sentence_transformers import SentenceTransformer


class RAGRetriever:
    """Retrieval-Augmented Generation using sentence-transformers"""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """Initialize with a sentence transformer model"""
        self.model = SentenceTransformer(model_name)
        self.documents = []
        self.embeddings = None
        self.metadata = []
        
        self.storage_path = Path("storage/rag_index")
        self.storage_path.mkdir(parents=True, exist_ok=True)
    
    def chunk_text(self, text: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """Split text into overlapping chunks"""
        if not text:
            return []
        
        words = text.split()
        chunks = []
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i:i + chunk_size])
            if chunk:
                chunks.append(chunk)
        
        return chunks
    
    def add_documents(self, documents: List[str], metadata: Optional[List[Dict]] = None):
        """Add documents to the retriever"""
        if not documents:
            return
        
        self.documents.extend(documents)
        
        if metadata:
            self.metadata.extend(metadata)
        else:
            self.metadata.extend([{"index": i} for i in range(len(documents))])
        
        new_embeddings = self.model.encode(documents, show_progress_bar=True)
        
        if self.embeddings is None:
            self.embeddings = new_embeddings
        else:
            self.embeddings = np.vstack([self.embeddings, new_embeddings])
    
    def add_from_repo_data(self, repo_data: Dict):
        """Add documents from ingested repository data"""
        documents = []
        metadata = []
        
        if repo_data.get("readme"):
            chunks = self.chunk_text(repo_data["readme"])
            for i, chunk in enumerate(chunks):
                documents.append(chunk)
                metadata.append({
                    "source": "readme",
                    "chunk_id": i,
                    "repo": repo_data.get("repo", "unknown")
                })
        
        for file_path, content in repo_data.get("test_files", {}).items():
            chunks = self.chunk_text(content)
            for i, chunk in enumerate(chunks):
                documents.append(chunk)
                metadata.append({
                    "source": "test_file",
                    "file_path": file_path,
                    "chunk_id": i,
                    "repo": repo_data.get("repo", "unknown")
                })
        
        for log in repo_data.get("ci_logs", []):
            log_text = json.dumps(log)
            documents.append(log_text)
            metadata.append({
                "source": "ci_log",
                "log_id": log.get("id"),
                "repo": repo_data.get("repo", "unknown")
            })
        
        if repo_data.get("src_structure"):
            src_text = json.dumps(repo_data["src_structure"])
            documents.append(src_text)
            metadata.append({
                "source": "src_structure",
                "repo": repo_data.get("repo", "unknown")
            })
        
        self.add_documents(documents, metadata)
    
    def add_from_openapi(self, openapi_spec: Dict):
        """Add documents from OpenAPI specification"""
        documents = []
        metadata = []
        
        if openapi_spec.get("info"):
            info_text = json.dumps(openapi_spec["info"])
            documents.append(info_text)
            metadata.append({
                "source": "openapi_info",
                "type": "general"
            })
        
        for path, methods in openapi_spec.get("paths", {}).items():
            for method, details in methods.items():
                endpoint_text = f"Endpoint: {method.upper()} {path}\n"
                endpoint_text += f"Summary: {details.get('summary', '')}\n"
                endpoint_text += f"Description: {details.get('description', '')}\n"
                endpoint_text += f"Details: {json.dumps(details)}"
                
                documents.append(endpoint_text)
                metadata.append({
                    "source": "openapi_endpoint",
                    "path": path,
                    "method": method
                })
        
        for schema_name, schema_def in openapi_spec.get("components", {}).get("schemas", {}).items():
            schema_text = f"Schema: {schema_name}\n{json.dumps(schema_def)}"
            documents.append(schema_text)
            metadata.append({
                "source": "openapi_schema",
                "schema_name": schema_name
            })
        
        self.add_documents(documents, metadata)
    
    def add_from_prd(self, prd_text: str):
        """Add documents from PRD/requirements document"""
        chunks = self.chunk_text(prd_text, chunk_size=300)
        metadata = [{"source": "prd", "chunk_id": i} for i in range(len(chunks))]
        self.add_documents(chunks, metadata)
    
    def retrieve(self, query: str, top_k: int = 5) -> List[Dict]:
        """Retrieve top-k most relevant documents"""
        if not self.documents or self.embeddings is None:
            return []
        
        query_embedding = self.model.encode([query])[0]
        
        similarities = np.dot(self.embeddings, query_embedding) / (
            np.linalg.norm(self.embeddings, axis=1) * np.linalg.norm(query_embedding)
        )
        
        top_indices = np.argsort(similarities)[-top_k:][::-1]
        
        results = []
        for idx in top_indices:
            results.append({
                "document": self.documents[idx],
                "metadata": self.metadata[idx],
                "score": float(similarities[idx])
            })
        
        return results
    
    def save_index(self, name: str = "default"):
        """Save the index to disk"""
        index_file = self.storage_path / f"{name}_index.pkl"
        
        index_data = {
            "documents": self.documents,
            "embeddings": self.embeddings,
            "metadata": self.metadata
        }
        
        with open(index_file, "wb") as f:
            pickle.dump(index_data, f)
        
        print(f"Index saved to {index_file}")
    
    def load_index(self, name: str = "default") -> bool:
        """Load the index from disk"""
        index_file = self.storage_path / f"{name}_index.pkl"
        
        if not index_file.exists():
            return False
        
        with open(index_file, "rb") as f:
            index_data = pickle.load(f)
        
        self.documents = index_data["documents"]
        self.embeddings = index_data["embeddings"]
        self.metadata = index_data["metadata"]
        
        print(f"Index loaded from {index_file}")
        return True
    
    def clear(self):
        """Clear all documents and embeddings"""
        self.documents = []
        self.embeddings = None
        self.metadata = []


if __name__ == "__main__":
    retriever = RAGRetriever()
    
    test_docs = [
        "The API endpoint /api/v1/users accepts GET and POST requests",
        "Authentication is required for all endpoints using Bearer tokens",
        "The transfer endpoint validates account balances before processing"
    ]
    
    retriever.add_documents(test_docs)
    
    results = retriever.retrieve("How does authentication work?", top_k=2)
    
    print("\n=== Retrieval Test ===")
    for i, result in enumerate(results):
        print(f"\n{i+1}. Score: {result['score']:.3f}")
        print(f"   Document: {result['document'][:100]}...")
