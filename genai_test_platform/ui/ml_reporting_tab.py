"""
ML Reporting Tab - Analytics dashboard with ML-based insights
"""
import streamlit as st
import requests
import pandas as pd
import numpy as np
from sklearn.cluster import KMeans
from sklearn.feature_extraction.text import TfidfVectorizer
from collections import Counter
import matplotlib.pyplot as plt


def render_ml_analytics(backend_url):
    """Render ML analytics dashboard"""
    
    try:
        response = requests.get(f"{backend_url}/report", timeout=10)
        if response.status_code == 200:
            report_data = response.json()
            
            if report_data.get("status") == "no_data":
                st.info("📊 No test results available yet. Run some tests first!")
                return
            
            report = report_data.get("report", {})
        else:
            st.error("Failed to fetch report")
            return
    except Exception as e:
        st.error(f"Error fetching report: {e}")
        return
    
    st.subheader("📈 Key Performance Indicators")
    
    summary = report.get("results", {}).get("summary", {})
    
    col1, col2, col3, col4, col5 = st.columns(5)
    
    with col1:
        st.metric("Total Tests", summary.get("total", 0))
    
    with col2:
        passed = summary.get("passed", 0)
        st.metric("Passed", passed, delta_color="normal")
    
    with col3:
        failed = summary.get("failed", 0)
        st.metric("Failed", failed, delta_color="inverse")
    
    with col4:
        pass_rate = summary.get("pass_rate", 0)
        st.metric("Pass Rate", f"{pass_rate}%")
    
    with col5:
        avg_duration = summary.get("avg_duration", 0)
        st.metric("Avg Duration", f"{avg_duration:.2f}s")
    
    st.divider()
    
    st.subheader("📊 Test Outcome Distribution")
    
    col1, col2 = st.columns(2)
    
    with col1:
        outcomes = {
            "Passed": summary.get("passed", 0),
            "Failed": summary.get("failed", 0),
            "Skipped": summary.get("skipped", 0),
            "Errors": summary.get("errors", 0)
        }
        
        outcomes = {k: v for k, v in outcomes.items() if v > 0}
        
        if outcomes:
            fig, ax = plt.subplots(figsize=(8, 6))
            colors = ['#2ecc71', '#e74c3c', '#f39c12', '#95a5a6']
            ax.pie(outcomes.values(), labels=outcomes.keys(), autopct='%1.1f%%', colors=colors[:len(outcomes)])
            ax.set_title("Test Outcome Distribution")
            st.pyplot(fig)
        else:
            st.info("No test data available")
    
    with col2:
        if outcomes:
            df_outcomes = pd.DataFrame(list(outcomes.items()), columns=["Outcome", "Count"])
            st.bar_chart(df_outcomes.set_index("Outcome"))
    
    st.divider()
    
    st.subheader("🤖 ML-Based Failure Analysis")
    
    failure_reasons = report.get("results", {}).get("failure_reasons", [])
    
    if failure_reasons and len(failure_reasons) >= 3:
        st.write("**Clustering failure patterns using K-Means...**")
        
        failure_texts = [fr.get("reason", "")[:500] for fr in failure_reasons]
        
        try:
            vectorizer = TfidfVectorizer(max_features=50, stop_words='english')
            X = vectorizer.fit_transform(failure_texts)
            
            n_clusters = min(3, len(failure_reasons))
            
            kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
            clusters = kmeans.fit_predict(X)
            
            cluster_groups = {}
            for i, cluster_id in enumerate(clusters):
                if cluster_id not in cluster_groups:
                    cluster_groups[cluster_id] = []
                cluster_groups[cluster_id].append({
                    "test_id": failure_reasons[i].get("test_id", "unknown"),
                    "reason": failure_reasons[i].get("reason", "")[:200]
                })
            
            for cluster_id, failures in cluster_groups.items():
                with st.expander(f"🔴 Failure Cluster {cluster_id + 1} ({len(failures)} failures)"):
                    for failure in failures[:5]:  # Show top 5
                        st.write(f"**Test**: `{failure['test_id']}`")
                        st.write(f"**Reason**: {failure['reason']}...")
                        st.divider()
                    
                    if len(failures) > 5:
                        st.write(f"*...and {len(failures) - 5} more failures*")
        
        except Exception as e:
            st.warning(f"Could not perform clustering: {e}")
            
            st.write("**Top Failure Reasons:**")
            for i, failure in enumerate(failure_reasons[:5], 1):
                st.write(f"{i}. **{failure.get('test_id')}**: {failure.get('reason', '')[:200]}...")
    
    elif failure_reasons:
        st.write("**Failure Reasons:**")
        for i, failure in enumerate(failure_reasons, 1):
            st.write(f"{i}. **{failure.get('test_id')}**: {failure.get('reason', '')[:200]}...")
    else:
        st.success("✓ No failures detected!")
    
    st.divider()
    
    st.subheader("📈 Historical Trends")
    
    try:
        response = requests.get(f"{backend_url}/report/trends", timeout=10)
        if response.status_code == 200:
            trends_data = response.json()
            
            if trends_data.get("status") == "success":
                trends = trends_data.get("trends", {})
                flaky_tests = trends_data.get("flaky_tests", [])
                top_failures = trends_data.get("top_failures", [])
                
                col1, col2 = st.columns(2)
                
                with col1:
                    st.metric("Average Pass Rate", f"{trends.get('avg_pass_rate', 0)}%")
                    st.metric("Trend", trends.get("trend", "unknown").replace("_", " ").title())
                    st.metric("Total Runs", trends.get("total_runs", 0))
                
                with col2:
                    pass_rates = trends.get("pass_rates_history", [])
                    if pass_rates:
                        df_trends = pd.DataFrame({
                            "Run": range(1, len(pass_rates) + 1),
                            "Pass Rate": pass_rates
                        })
                        st.line_chart(df_trends.set_index("Run"))
                
                if flaky_tests:
                    st.divider()
                    st.subheader("⚠️ Flaky Tests Detected")
                    st.write("Tests that fail intermittently:")
                    
                    df_flaky = pd.DataFrame(flaky_tests)
                    st.dataframe(df_flaky, use_container_width=True)
                
                if top_failures:
                    st.divider()
                    st.subheader("🔝 Most Common Failures")
                    
                    for i, failure in enumerate(top_failures, 1):
                        with st.expander(f"{i}. Failure Pattern (occurred {failure.get('count')} times)"):
                            st.write(f"**Reason**: {failure.get('reason', '')[:300]}...")
                            st.write(f"**Affected Tests**: {', '.join(failure.get('affected_tests', [])[:5])}")
            else:
                st.info("Not enough historical data for trend analysis")
        else:
            st.warning("Could not fetch historical trends")
    
    except Exception as e:
        st.warning(f"Could not fetch trends: {e}")
    
    st.divider()
    
    st.subheader("📋 Test Details")
    
    test_details = report.get("test_details", [])
    
    if test_details:
        df_data = []
        for test in test_details:
            df_data.append({
                "Test ID": test.get("nodeid", "unknown").split("::")[-1],
                "Outcome": test.get("outcome", "unknown"),
                "Duration (s)": round(test.get("duration", 0), 3)
            })
        
        df_tests = pd.DataFrame(df_data)
        
        outcome_filter = st.multiselect(
            "Filter by Outcome",
            options=df_tests["Outcome"].unique(),
            default=df_tests["Outcome"].unique()
        )
        
        filtered_df = df_tests[df_tests["Outcome"].isin(outcome_filter)]
        st.dataframe(filtered_df, use_container_width=True)
        
        csv = filtered_df.to_csv(index=False)
        st.download_button(
            label="📥 Download Test Details (CSV)",
            data=csv,
            file_name="test_details.csv",
            mime="text/csv"
        )
    else:
        st.info("No test details available")
    
    st.divider()
    
    st.subheader("💡 Recommendations")
    
    recommendations = []
    
    if pass_rate < 70:
        recommendations.append("⚠️ Pass rate is below 70%. Review failed tests and fix critical issues.")
    
    if summary.get("errors", 0) > 0:
        recommendations.append("🔧 Test errors detected. Check test setup and environment configuration.")
    
    if flaky_tests:
        recommendations.append(f"🔄 {len(flaky_tests)} flaky tests detected. Investigate and stabilize these tests.")
    
    if avg_duration > 5:
        recommendations.append("⏱️ Average test duration is high. Consider optimizing slow tests.")
    
    if not recommendations:
        recommendations.append("✅ All metrics look good! Keep up the great work.")
    
    for rec in recommendations:
        st.write(rec)


if __name__ == "__main__":
    st.set_page_config(page_title="ML Analytics", layout="wide")
    render_ml_analytics("http://localhost:8000")
