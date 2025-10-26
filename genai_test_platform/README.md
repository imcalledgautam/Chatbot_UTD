# GenAI-Powered Backend Test Automation Platform (POC)

A comprehensive AI-powered platform for automated backend test generation, validation, and execution using Mistral 7B (via Ollama) with Retrieval-Augmented Generation (RAG).

## 🎯 Overview

This platform automatically:
- Ingests project context from GitHub repositories via DevOps APIs
- Accepts manual uploads of OpenAPI specs and PRDs
- Generates comprehensive backend test cases using Mistral 7B LLM
- Validates tests against OpenAPI specifications and compliance rules
- Executes tests and provides ML-based analytics
- Supports human-in-the-loop review and approval

**Key Features:**
- 🤖 AI-powered test generation using Mistral 7B (Ollama)
- 📊 ML-based failure analysis and clustering
- 🔍 RAG-based context retrieval with sentence-transformers
- ✅ OpenAPI contract validation
- 📈 Historical trend analysis and flaky test detection
- 👤 Human-in-the-loop review interface
- 🚀 CI/CD integration with GitHub Actions
- 🏠 100% on-premises/local deployment

## 📁 Architecture

```
genai_test_platform/
├── app/
│   ├── main.py                   # FastAPI backend API
│   ├── agents/
│   │   ├── devops_ingestor.py    # GitHub API integration
│   │   ├── test_case_agent.py    # LLM test generation (Mistral)
│   │   ├── script_generator.py   # Jinja → pytest conversion
│   │   ├── contract_builder.py   # OpenAPI validation
│   │   └── reporter_agent.py     # Test result aggregation
│   ├── utils/
│   │   ├── rag_retriever.py      # RAG with sentence-transformers
│   │   ├── validators.py         # Input validation
│   │   └── logger.py             # Logging utilities
│   ├── templates/
│   │   └── pytest_api_test.j2    # Pytest template
│   └── storage/
│       ├── devops_ingest/        # Ingested repo data
│       ├── synthetic_data/       # Synthetic datasets
│       ├── outputs/              # Test results
│       └── rag_index/            # Vector embeddings
├── ui/
│   ├── app_ui.py                 # Streamlit main interface
│   └── ml_reporting_tab.py       # ML analytics dashboard
├── mock_backend/
│   └── app.py                    # Mock API server for testing
├── tools/
│   └── make_synthetic_dataset.py # Synthetic data generator
├── tests/generated/              # Generated pytest scripts
├── .github/workflows/
│   └── generate-tests.yml        # CI/CD workflow
├── .env                          # Environment configuration
└── README.md                     # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.10+
- [Ollama](https://ollama.com/) installed and running
- GitHub personal access token (optional, for repo ingestion)

### Installation

1. **Install Python dependencies:**

```bash
cd genai_test_platform
pip install fastapi uvicorn streamlit requests pyyaml langchain \
    sentence-transformers faker scikit-learn matplotlib pytest \
    python-dotenv jinja2 httpx pandas numpy
```

2. **Install and start Ollama:**

```bash
# Install Ollama (if not already installed)
curl -fsSL https://ollama.com/install.sh | sh

# Start Ollama server
ollama serve

# Pull Mistral 7B model (in another terminal)
ollama pull mistral:7b
```

3. **Configure environment variables:**

Edit `.env` file:
```bash
GITHUB_TOKEN=your_github_token_here  # Optional
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=mistral:7b
MOCK_BACKEND_URL=http://localhost:9000
BACKEND_URL=http://localhost:8000
```

4. **Generate synthetic data (for offline testing):**

```bash
python tools/make_synthetic_dataset.py
```

### Running the Platform

**Terminal 1 - Mock Backend:**
```bash
cd genai_test_platform
uvicorn mock_backend.app:app --reload --port 9000
```

**Terminal 2 - Main API:**
```bash
cd genai_test_platform
uvicorn app.main:app --reload --port 8000
```

**Terminal 3 - Streamlit UI:**
```bash
cd genai_test_platform
streamlit run ui/app_ui.py
```

Access the UI at: http://localhost:8501

## 📖 Usage Guide

### 1. Context Ingestion

#### Option A: GitHub Repository
1. Navigate to "📥 Ingest Data" tab
2. Select "GitHub Repository"
3. Enter repository URL (e.g., `imcalledgautam/Chatbot_UTD`)
4. Click "🔄 Ingest Repository"

The system will fetch:
- README.md
- Test files from `/tests/` folder
- Source code structure
- CI/CD logs (if accessible)

#### Option B: Upload OpenAPI Spec
1. Navigate to "📥 Ingest Data" tab
2. Select "Upload OpenAPI Spec"
3. Upload `.json`, `.yaml`, or `.yml` file
4. System validates and indexes the specification

#### Option C: Upload PRD
1. Navigate to "📥 Ingest Data" tab
2. Select "Upload PRD"
3. Upload `.txt`, `.md`, or `.pdf` file
4. System chunks and indexes the document

### 2. Generate Test Cases

1. Navigate to "🧪 Generate Tests" tab
2. Configure generation parameters:
   - **Query**: Describe desired test coverage
   - **Top-k**: Number of context chunks to retrieve (3-20)
   - **Additional Context**: Optional specific requirements
3. Click "🎯 Generate Test Cases"

The system will:
- Retrieve relevant context using RAG
- Generate test cases using Mistral 7B
- Validate against OpenAPI spec
- Display results with validation status

### 3. Review and Approve Tests

1. Navigate to "👤 Review Tests" tab
2. Review each generated test case:
   - Endpoint and method
   - Preconditions and steps
   - Expected results
3. Check/uncheck tests to approve/reject
4. Click "💾 Save Approved Tests"

### 4. Execute Tests

1. Navigate to "▶️ Execute Tests" tab
2. Click "📝 Generate Scripts" to create pytest files
3. Select test file and pytest arguments
4. Click "▶️ Run Tests"

Results include:
- Pass/fail counts
- Pass rate percentage
- Test duration
- Detailed output logs

### 5. Analyze Results

Navigate to "📊 ML Analytics" tab to view:

- **KPIs**: Total tests, pass rate, duration
- **Test Distribution**: Pie and bar charts
- **ML-Based Failure Analysis**: K-Means clustering of failures
- **Historical Trends**: Pass rate over time
- **Flaky Tests**: Tests with intermittent failures
- **Top Failures**: Most common failure patterns
- **Recommendations**: AI-generated improvement suggestions

## 🔌 API Endpoints

### Backend API (Port 8000)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | API information |
| `/ingest` | POST | Ingest GitHub repository |
| `/upload/openapi` | POST | Upload OpenAPI spec |
| `/upload/prd` | POST | Upload PRD document |
| `/generate/tests` | POST | Generate test cases with AI |
| `/generate/scripts` | POST | Generate pytest scripts |
| `/validate/tests` | POST | Validate test cases |
| `/run` | POST | Execute pytest tests |
| `/report` | GET | Get latest test report |
| `/report/trends` | GET | Get historical trends |
| `/status` | GET | Platform status |

### Mock Backend API (Port 9000)

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/api/v1/health` | GET | Health check |
| `/api/v1/users` | GET, POST | User management |
| `/api/v1/users/{userId}` | GET, PUT, DELETE | User operations |
| `/api/v1/transfers` | GET, POST | Transfer management |
| `/api/v1/transfers/{transferId}` | GET | Transfer details |
| `/api/v1/accounts` | GET | Account listing |
| `/api/v1/accounts/{accountId}` | GET | Account details |
| `/api/v1/accounts/{accountId}/balance` | GET | Account balance |

## 🧪 Test Case Schema

Generated test cases follow this JSON schema:

```json
{
  "id": "TC-XXX-001",
  "endpoint": "/api/v1/endpoint",
  "method": "POST",
  "title": "Brief test description",
  "preconditions": ["List of preconditions"],
  "steps": ["Step 1", "Step 2"],
  "expected": {
    "status": 201,
    "json_asserts": ["$.field", "$.status == 'value'"]
  },
  "priority": "High|Medium|Low",
  "tags": ["functional", "positive"],
  "payload": {"key": "value"}
}
```

## 🤖 AI/ML Components

### 1. Test Generation (Mistral 7B)
- **Model**: Mistral 7B via Ollama
- **Approach**: RAG-based generation with context retrieval
- **Context Sources**: Repo data, OpenAPI spec, PRD, compliance rules
- **Output**: Structured JSON test cases

### 2. RAG Retriever
- **Model**: sentence-transformers (all-MiniLM-L6-v2)
- **Chunking**: 500 words with 50-word overlap
- **Retrieval**: Cosine similarity, top-k selection
- **Storage**: In-memory with pickle persistence

### 3. ML Analytics
- **Failure Clustering**: K-Means on TF-IDF vectors
- **Trend Analysis**: Pass rate regression over time
- **Flaky Detection**: Statistical analysis of test outcomes
- **Pattern Recognition**: Frequency analysis of failure reasons

## 🔧 Configuration

### Environment Variables

```bash
# GitHub API (optional)
GITHUB_TOKEN=ghp_xxxxxxxxxxxxx

# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=mistral:7b

# Backend URLs
MOCK_BACKEND_URL=http://localhost:9000
BACKEND_URL=http://localhost:8000
```

### Ollama Models

The platform uses Mistral 7B by default. To use a different model:

```bash
# Pull alternative model
ollama pull llama2:7b

# Update .env
OLLAMA_MODEL=llama2:7b
```

## 🚀 CI/CD Integration

### GitHub Actions

The platform includes a GitHub Actions workflow for automated test generation.

**Trigger Options:**
1. **Manual Dispatch**: Run workflow manually with custom inputs
2. **PR Label**: Add `generate-tests` label to PR

**Workflow Steps:**
1. Install dependencies
2. Start Ollama and pull Mistral 7B
3. Generate synthetic data
4. Start mock backend and main API
5. Ingest repository/upload spec
6. Generate test cases
7. Generate pytest scripts
8. Execute tests
9. Upload results as artifacts
10. Comment on PR with summary

**Usage:**

```bash
# Via GitHub UI: Actions → Generate Tests → Run workflow

# Or add label to PR:
gh pr edit <PR_NUMBER> --add-label generate-tests
```

## 📊 Success Metrics

| Metric | Target | Description |
|--------|--------|-------------|
| Ingestion Coverage | 100% | README + tests + logs fetched |
| LLM Output Valid JSON | ≥95% | Test cases in correct format |
| Rule Validation Accuracy | ≥90% | Tests pass OpenAPI validation |
| Test Execution Success | ≥70% | Generated tests execute successfully |
| ML Cluster Explanations | Top 3 | Failure patterns identified |
| End-to-End Runtime | <10 min | Complete workflow execution |

## 🛠️ Development

### Project Structure

- **Agents**: Independent modules for specific tasks (ingest, generate, validate, report)
- **Utils**: Shared utilities (RAG, validators, logging)
- **Templates**: Jinja2 templates for code generation
- **Storage**: Persistent data (ingested repos, embeddings, results)

### Adding New Agents

1. Create new file in `app/agents/`
2. Implement agent class with clear interface
3. Register in `app/main.py`
4. Add API endpoint if needed
5. Update UI to expose functionality

### Extending OpenAPI Support

Modify `app/agents/contract_builder.py`:
- Add new validation rules
- Support additional OpenAPI features
- Enhance schema validation

### Custom Test Templates

Edit `app/templates/pytest_api_test.j2`:
- Modify pytest structure
- Add custom assertions
- Include setup/teardown logic

## 🐛 Troubleshooting

### Ollama Connection Issues

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Restart Ollama
pkill ollama
ollama serve

# Verify model is pulled
ollama list
```

### Import Errors

```bash
# Ensure all dependencies are installed
pip install -r requirements.txt  # If you create one

# Or install individually
pip install fastapi uvicorn streamlit ...
```

### GitHub API Rate Limits

- Use authenticated requests with `GITHUB_TOKEN`
- Unauthenticated: 60 requests/hour
- Authenticated: 5000 requests/hour

### Test Generation Failures

1. Check Ollama is running and model is loaded
2. Verify sufficient context is provided (repo/spec/PRD)
3. Review logs in `storage/logs/api.log`
4. Try with synthetic data for offline testing

## 📝 Example Workflows

### Workflow 1: GitHub Repo → Tests

```bash
# 1. Start services
uvicorn mock_backend.app:app --port 9000 &
uvicorn app.main:app --port 8000 &
streamlit run ui/app_ui.py

# 2. In UI: Ingest repo
# 3. Generate tests
# 4. Review and approve
# 5. Execute tests
# 6. Analyze results
```

### Workflow 2: OpenAPI Spec → Tests

```bash
# 1. Start services (same as above)

# 2. Upload OpenAPI spec via UI

# 3. Generate tests with context:
curl -X POST http://localhost:8000/generate/tests \
  -H "Content-Type: application/json" \
  -d '{"query": "Generate tests for financial API", "top_k": 10}'

# 4. Generate scripts:
curl -X POST http://localhost:8000/generate/scripts \
  -H "Content-Type: application/json" \
  -d '{"base_url": "http://localhost:9000", "group_by": "endpoint"}'

# 5. Run tests:
curl -X POST http://localhost:8000/run \
  -H "Content-Type: application/json" \
  -d '{"pytest_args": "-v"}'
```

### Workflow 3: Offline with Synthetic Data

```bash
# 1. Generate synthetic data
python tools/make_synthetic_dataset.py

# 2. Start services
uvicorn mock_backend.app:app --port 9000 &
uvicorn app.main:app --port 8000 &

# 3. Upload synthetic OpenAPI spec
curl -X POST http://localhost:8000/upload/openapi \
  -F "file=@storage/synthetic_data/synthetic_openapi.json"

# 4. Continue with test generation...
```

## 🔒 Security Considerations

- **Secrets**: Never commit `.env` file with real tokens
- **API Keys**: Use environment variables for all credentials
- **Data Privacy**: All data processed locally (no external APIs)
- **Network**: Mock backend should not be exposed publicly
- **Authentication**: Add auth to FastAPI endpoints for production

## 🎓 Learning Resources

- [Ollama Documentation](https://ollama.com/docs)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [OpenAPI Specification](https://swagger.io/specification/)
- [Pytest Documentation](https://docs.pytest.org/)
- [Sentence Transformers](https://www.sbert.net/)

## 📄 License

This is a proof-of-concept project. See LICENSE file for details.

## 🤝 Contributing

This is a POC project. For production use:
1. Add comprehensive error handling
2. Implement authentication/authorization
3. Add database persistence (PostgreSQL/MongoDB)
4. Enhance ML models with fine-tuning
5. Add support for more DevOps platforms (GitLab, Azure DevOps)
6. Implement distributed test execution
7. Add real-time collaboration features

## 📞 Support

For issues or questions:
1. Check troubleshooting section
2. Review logs in `storage/logs/`
3. Test with synthetic data to isolate issues
4. Verify all services are running

## 🎯 Roadmap

- [ ] Support for additional LLMs (GPT-4, Claude, Llama 3)
- [ ] GraphQL API support
- [ ] Integration with test management tools (TestRail, Zephyr)
- [ ] Advanced ML models for test prioritization
- [ ] Multi-language support (Java, JavaScript, Go)
- [ ] Docker containerization
- [ ] Kubernetes deployment
- [ ] Real-time test execution monitoring
- [ ] Test maintenance and update suggestions

---

**Built with ❤️ using Mistral 7B, FastAPI, Streamlit, and RAG**
