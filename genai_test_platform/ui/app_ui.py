"""
Streamlit UI - Main interface for GenAI Test Platform
"""
import streamlit as st
import requests
import json
import pandas as pd
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent))

BACKEND_URL = "http://localhost:8000"

st.set_page_config(
    page_title="GenAI Test Automation Platform",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

if "test_cases" not in st.session_state:
    st.session_state.test_cases = []
if "selected_tests" not in st.session_state:
    st.session_state.selected_tests = []
if "generated_scripts" not in st.session_state:
    st.session_state.generated_scripts = []
if "test_results" not in st.session_state:
    st.session_state.test_results = None

def call_api(endpoint, method="GET", data=None, files=None):
    """Call backend API"""
    url = f"{BACKEND_URL}{endpoint}"
    try:
        if method == "GET":
            response = requests.get(url, timeout=30)
        elif method == "POST":
            if files:
                response = requests.post(url, files=files, timeout=60)
            else:
                response = requests.post(url, json=data, timeout=120)
        
        if response.status_code in [200, 201]:
            return response.json()
        else:
            st.error(f"API Error: {response.status_code} - {response.text}")
            return None
    except requests.exceptions.ConnectionError:
        st.error(f"Cannot connect to backend at {BACKEND_URL}. Please ensure the backend is running.")
        return None
    except Exception as e:
        st.error(f"Error calling API: {e}")
        return None

st.title("🤖 GenAI Test Automation Platform")
st.markdown("AI-powered backend test generation and execution")

with st.sidebar:
    st.header("📋 Navigation")
    
    tab_selection = st.radio(
        "Select Tab",
        ["🏠 Home", "📥 Ingest Data", "🧪 Generate Tests", "▶️ Execute Tests", "📊 ML Analytics", "👤 Review Tests"],
        label_visibility="collapsed"
    )
    
    st.divider()
    
    st.header("⚙️ Settings")
    mock_backend_url = st.text_input("Mock Backend URL", value="http://localhost:9000")
    
    st.divider()
    
    if st.button("🔍 Check Status"):
        status = call_api("/status")
        if status:
            st.success("✓ Backend connected")
            st.json(status)

if tab_selection == "🏠 Home":
    st.header("Welcome to GenAI Test Automation Platform")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Test Cases Generated", len(st.session_state.test_cases))
    
    with col2:
        st.metric("Scripts Generated", len(st.session_state.generated_scripts))
    
    with col3:
        if st.session_state.test_results:
            summary = st.session_state.test_results.get("report", {}).get("results", {}).get("summary", {})
            pass_rate = summary.get("pass_rate", 0)
            st.metric("Pass Rate", f"{pass_rate}%")
        else:
            st.metric("Pass Rate", "N/A")
    
    st.divider()
    
    st.subheader("🚀 Quick Start")
    st.markdown("""
    1. **Ingest Data**: Upload OpenAPI spec, PRD, or connect to a GitHub repository
    2. **Generate Tests**: Use AI to generate comprehensive test cases
    3. **Execute Tests**: Run generated tests against your mock backend
    4. **Review Results**: Analyze test results with ML-powered insights
    """)
    
    st.divider()
    
    st.subheader("📖 System Flow")
    st.markdown("""
    - **Context Ingestion**: Fetch repo data via GitHub API or upload files
    - **RAG-based Generation**: Use Mistral 7B to generate test cases with context
    - **Validation**: Validate against OpenAPI spec and business rules
    - **Script Generation**: Convert test cases to pytest scripts
    - **Execution**: Run tests and collect results
    - **ML Analytics**: Analyze patterns and trends
    """)

elif tab_selection == "📥 Ingest Data":
    st.header("📥 Data Ingestion")
    
    ingest_method = st.radio("Select Ingestion Method", ["GitHub Repository", "Upload OpenAPI Spec", "Upload PRD"])
    
    if ingest_method == "GitHub Repository":
        st.subheader("🔗 Connect to GitHub Repository")
        
        repo_url = st.text_input(
            "Repository URL",
            placeholder="https://github.com/owner/repo or owner/repo",
            help="Enter GitHub repository URL or owner/repo format"
        )
        
        if st.button("🔄 Ingest Repository", type="primary"):
            if repo_url:
                with st.spinner("Ingesting repository data..."):
                    result = call_api("/ingest", method="POST", data={"repo_url": repo_url})
                    
                    if result and result.get("status") == "success":
                        st.success(f"✓ {result.get('message')}")
                        st.json(result.get("summary"))
                    else:
                        st.error("Failed to ingest repository")
            else:
                st.warning("Please enter a repository URL")
    
    elif ingest_method == "Upload OpenAPI Spec":
        st.subheader("📄 Upload OpenAPI Specification")
        
        uploaded_file = st.file_uploader(
            "Choose OpenAPI file",
            type=["json", "yaml", "yml"],
            help="Upload OpenAPI 3.0 specification"
        )
        
        if uploaded_file and st.button("📤 Upload OpenAPI Spec", type="primary"):
            with st.spinner("Processing OpenAPI spec..."):
                files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
                result = call_api("/upload/openapi", method="POST", files=files)
                
                if result and result.get("status") in ["success", "warning"]:
                    st.success(f"✓ {result.get('message')}")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Endpoints", result.get("endpoints_count", 0))
                    with col2:
                        st.metric("Schemas", result.get("schemas_count", 0))
                    
                    if result.get("errors"):
                        st.warning("Validation issues found:")
                        for error in result["errors"]:
                            st.write(f"- {error}")
                else:
                    st.error("Failed to upload OpenAPI spec")
    
    else:  # Upload PRD
        st.subheader("📝 Upload PRD/Requirements Document")
        
        uploaded_file = st.file_uploader(
            "Choose PRD file",
            type=["txt", "md", "pdf"],
            help="Upload Product Requirements Document"
        )
        
        if uploaded_file and st.button("📤 Upload PRD", type="primary"):
            with st.spinner("Processing PRD..."):
                files = {"file": (uploaded_file.name, uploaded_file.getvalue())}
                result = call_api("/upload/prd", method="POST", files=files)
                
                if result and result.get("status") == "success":
                    st.success(f"✓ {result.get('message')}")
                    st.metric("Document Size", f"{result.get('size', 0)} bytes")
                else:
                    st.error("Failed to upload PRD")

elif tab_selection == "🧪 Generate Tests":
    st.header("🧪 Generate Test Cases")
    
    st.subheader("Generation Parameters")
    
    col1, col2 = st.columns(2)
    
    with col1:
        query = st.text_area(
            "Query/Context",
            value="Generate comprehensive backend test cases",
            help="Describe what kind of tests you want to generate"
        )
        
        top_k = st.slider("Context Chunks (top-k)", min_value=3, max_value=20, value=10)
    
    with col2:
        additional_context = st.text_area(
            "Additional Context (Optional)",
            placeholder="Add any specific requirements or constraints...",
            help="Provide additional context for test generation"
        )
    
    if st.button("🎯 Generate Test Cases", type="primary"):
        with st.spinner("Generating test cases with AI... This may take a minute."):
            result = call_api(
                "/generate/tests",
                method="POST",
                data={
                    "query": query,
                    "top_k": top_k,
                    "additional_context": additional_context if additional_context else None
                }
            )
            
            if result and result.get("status") == "success":
                st.session_state.test_cases = result.get("test_cases", [])
                
                validation = result.get("validation", {})
                
                st.success(f"✓ Generated {validation.get('total', 0)} test cases")
                
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Total", validation.get("total", 0))
                with col2:
                    st.metric("Valid", validation.get("valid", 0), delta_color="normal")
                with col3:
                    st.metric("Invalid", validation.get("invalid", 0), delta_color="inverse")
                
                if result.get("invalid_cases"):
                    with st.expander("⚠️ View Invalid Test Cases"):
                        for invalid in result["invalid_cases"]:
                            st.write(f"**Test ID**: {invalid['test_case'].get('id', 'N/A')}")
                            st.write("**Issues**:")
                            for issue in invalid["issues"]:
                                st.write(f"- {issue}")
                            st.divider()
            else:
                st.error("Failed to generate test cases")
    
    if st.session_state.test_cases:
        st.divider()
        st.subheader("📋 Generated Test Cases")
        
        df_data = []
        for tc in st.session_state.test_cases:
            df_data.append({
                "ID": tc.get("id"),
                "Endpoint": tc.get("endpoint"),
                "Method": tc.get("method"),
                "Title": tc.get("title"),
                "Priority": tc.get("priority"),
                "Tags": ", ".join(tc.get("tags", []))
            })
        
        df = pd.DataFrame(df_data)
        st.dataframe(df, use_container_width=True)
        
        if st.button("💾 Download Test Cases (JSON)"):
            json_str = json.dumps(st.session_state.test_cases, indent=2)
            st.download_button(
                label="Download JSON",
                data=json_str,
                file_name="generated_test_cases.json",
                mime="application/json"
            )

elif tab_selection == "▶️ Execute Tests":
    st.header("▶️ Execute Tests")
    
    if not st.session_state.test_cases:
        st.warning("⚠️ No test cases available. Please generate test cases first.")
    else:
        st.subheader("1️⃣ Generate Pytest Scripts")
        
        col1, col2 = st.columns(2)
        
        with col1:
            base_url = st.text_input("Base URL", value=mock_backend_url)
        
        with col2:
            group_by = st.selectbox("Group By", ["single", "endpoint", "batch"])
        
        if st.button("📝 Generate Scripts", type="primary"):
            with st.spinner("Generating pytest scripts..."):
                result = call_api(
                    "/generate/scripts",
                    method="POST",
                    data={
                        "base_url": base_url,
                        "group_by": group_by
                    }
                )
                
                if result and result.get("status") == "success":
                    st.session_state.generated_scripts = result.get("files", [])
                    st.success(f"✓ {result.get('message')}")
                    st.metric("Test Count", result.get("test_count", 0))
                else:
                    st.error("Failed to generate scripts")
        
        if st.session_state.generated_scripts:
            st.divider()
            st.subheader("2️⃣ Run Tests")
            
            test_file = st.selectbox("Select Test File", st.session_state.generated_scripts)
            pytest_args = st.text_input("Pytest Arguments", value="-v")
            
            if st.button("▶️ Run Tests", type="primary"):
                with st.spinner("Running tests... This may take a while."):
                    result = call_api(
                        "/run",
                        method="POST",
                        data={
                            "test_file": test_file,
                            "pytest_args": pytest_args
                        }
                    )
                    
                    if result:
                        st.session_state.test_results = result
                        
                        if result.get("status") == "success":
                            report = result.get("report", {})
                            summary = report.get("results", {}).get("summary", {})
                            
                            st.success("✓ Tests completed")
                            
                            col1, col2, col3, col4 = st.columns(4)
                            with col1:
                                st.metric("Total", summary.get("total", 0))
                            with col2:
                                st.metric("Passed", summary.get("passed", 0), delta_color="normal")
                            with col3:
                                st.metric("Failed", summary.get("failed", 0), delta_color="inverse")
                            with col4:
                                st.metric("Pass Rate", f"{summary.get('pass_rate', 0)}%")
                            
                            with st.expander("📄 Test Output"):
                                st.code(result.get("stdout", ""), language="text")
                            
                            if result.get("stderr"):
                                with st.expander("⚠️ Errors"):
                                    st.code(result.get("stderr", ""), language="text")
                        else:
                            st.warning("Tests completed but results may be incomplete")
                            st.code(result.get("stdout", ""), language="text")
                    else:
                        st.error("Failed to run tests")

elif tab_selection == "📊 ML Analytics":
    st.header("📊 ML Analytics Dashboard")
    
    from ui.ml_reporting_tab import render_ml_analytics
    render_ml_analytics(BACKEND_URL)

elif tab_selection == "👤 Review Tests":
    st.header("👤 Human-in-the-Loop Review")
    
    if not st.session_state.test_cases:
        st.warning("⚠️ No test cases available. Please generate test cases first.")
    else:
        st.subheader("Review and Approve Test Cases")
        
        st.markdown("Select test cases to approve and include in the final test suite.")
        
        approved_tests = []
        
        for i, tc in enumerate(st.session_state.test_cases):
            with st.expander(f"**{tc.get('id')}**: {tc.get('title')}", expanded=False):
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**Endpoint**: {tc.get('method')} {tc.get('endpoint')}")
                    st.write(f"**Priority**: {tc.get('priority')}")
                    st.write(f"**Tags**: {', '.join(tc.get('tags', []))}")
                    
                    st.write("**Preconditions**:")
                    for pre in tc.get("preconditions", []):
                        st.write(f"- {pre}")
                    
                    st.write("**Steps**:")
                    for j, step in enumerate(tc.get("steps", []), 1):
                        st.write(f"{j}. {step}")
                    
                    st.write("**Expected**:")
                    st.json(tc.get("expected", {}))
                
                with col2:
                    approved = st.checkbox("✓ Approve", key=f"approve_{i}", value=True)
                    
                    if approved:
                        approved_tests.append(tc)
        
        st.divider()
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Tests", len(st.session_state.test_cases))
        with col2:
            st.metric("Approved", len(approved_tests))
        with col3:
            st.metric("Rejected", len(st.session_state.test_cases) - len(approved_tests))
        
        if st.button("💾 Save Approved Tests", type="primary"):
            st.session_state.test_cases = approved_tests
            st.success(f"✓ Saved {len(approved_tests)} approved test cases")

st.divider()
st.markdown("---")
st.markdown("**GenAI Test Automation Platform** | Powered by Mistral 7B & RAG")
