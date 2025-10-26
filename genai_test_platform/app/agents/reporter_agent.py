"""
Reporter Agent - Aggregates and analyzes test results
"""
import json
from pathlib import Path
from typing import Dict, List, Optional
from datetime import datetime
from collections import defaultdict


class ReporterAgent:
    """Aggregates test results and generates reports"""
    
    def __init__(self, storage_dir: str = "storage/outputs"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(parents=True, exist_ok=True)
    
    def parse_pytest_results(self, results_file: str) -> Dict:
        """Parse pytest JSON report"""
        try:
            with open(results_file, "r") as f:
                data = json.load(f)
            
            return data
        except Exception as e:
            print(f"Error parsing pytest results: {e}")
            return {}
    
    def aggregate_results(self, test_results: List[Dict]) -> Dict:
        """Aggregate multiple test results"""
        
        total_tests = len(test_results)
        passed = sum(1 for t in test_results if t.get("outcome") == "passed")
        failed = sum(1 for t in test_results if t.get("outcome") == "failed")
        skipped = sum(1 for t in test_results if t.get("outcome") == "skipped")
        errors = sum(1 for t in test_results if t.get("outcome") == "error")
        
        total_duration = sum(t.get("duration", 0) for t in test_results)
        avg_duration = total_duration / total_tests if total_tests > 0 else 0
        
        pass_rate = (passed / total_tests * 100) if total_tests > 0 else 0
        
        by_outcome = defaultdict(list)
        for test in test_results:
            outcome = test.get("outcome", "unknown")
            by_outcome[outcome].append(test)
        
        failure_reasons = []
        for test in by_outcome.get("failed", []):
            reason = test.get("call", {}).get("longrepr", "Unknown error")
            failure_reasons.append({
                "test_id": test.get("nodeid", "unknown"),
                "reason": reason
            })
        
        return {
            "summary": {
                "total": total_tests,
                "passed": passed,
                "failed": failed,
                "skipped": skipped,
                "errors": errors,
                "pass_rate": round(pass_rate, 2),
                "total_duration": round(total_duration, 2),
                "avg_duration": round(avg_duration, 2)
            },
            "by_outcome": dict(by_outcome),
            "failure_reasons": failure_reasons
        }
    
    def generate_report(self, test_results: List[Dict], metadata: Optional[Dict] = None) -> Dict:
        """Generate comprehensive test report"""
        
        aggregated = self.aggregate_results(test_results)
        
        report = {
            "generated_at": datetime.now().isoformat(),
            "metadata": metadata or {},
            "results": aggregated,
            "test_details": test_results
        }
        
        report_file = self.storage_dir / "latest_run_results.json"
        with open(report_file, "w") as f:
            json.dump(report, f, indent=2)
        
        print(f"✓ Report saved to {report_file}")
        
        return report
    
    def get_historical_reports(self, limit: int = 10) -> List[Dict]:
        """Get historical test reports"""
        reports = []
        
        for report_file in sorted(self.storage_dir.glob("run_*.json"), reverse=True)[:limit]:
            try:
                with open(report_file, "r") as f:
                    report = json.load(f)
                    reports.append(report)
            except Exception as e:
                print(f"Error loading report {report_file}: {e}")
        
        return reports
    
    def analyze_trends(self, reports: List[Dict]) -> Dict:
        """Analyze trends across multiple test runs"""
        
        if not reports:
            return {}
        
        pass_rates = []
        total_tests = []
        timestamps = []
        
        for report in reports:
            summary = report.get("results", {}).get("summary", {})
            pass_rates.append(summary.get("pass_rate", 0))
            total_tests.append(summary.get("total", 0))
            timestamps.append(report.get("generated_at", ""))
        
        avg_pass_rate = sum(pass_rates) / len(pass_rates) if pass_rates else 0
        
        if len(pass_rates) >= 2:
            recent_avg = sum(pass_rates[:3]) / min(3, len(pass_rates))
            older_avg = sum(pass_rates[-3:]) / min(3, len(pass_rates))
            
            if recent_avg > older_avg + 5:
                trend = "improving"
            elif recent_avg < older_avg - 5:
                trend = "declining"
            else:
                trend = "stable"
        else:
            trend = "insufficient_data"
        
        return {
            "avg_pass_rate": round(avg_pass_rate, 2),
            "trend": trend,
            "total_runs": len(reports),
            "pass_rates_history": pass_rates,
            "timestamps": timestamps
        }
    
    def identify_flaky_tests(self, reports: List[Dict]) -> List[Dict]:
        """Identify tests that fail intermittently"""
        
        test_outcomes = defaultdict(list)
        
        for report in reports:
            for test in report.get("test_details", []):
                test_id = test.get("nodeid", "unknown")
                outcome = test.get("outcome", "unknown")
                test_outcomes[test_id].append(outcome)
        
        flaky_tests = []
        
        for test_id, outcomes in test_outcomes.items():
            if len(outcomes) >= 3:
                has_pass = "passed" in outcomes
                has_fail = "failed" in outcomes
                
                if has_pass and has_fail:
                    fail_rate = outcomes.count("failed") / len(outcomes) * 100
                    flaky_tests.append({
                        "test_id": test_id,
                        "total_runs": len(outcomes),
                        "failures": outcomes.count("failed"),
                        "fail_rate": round(fail_rate, 2)
                    })
        
        return sorted(flaky_tests, key=lambda x: x["fail_rate"], reverse=True)
    
    def get_top_failures(self, reports: List[Dict], top_n: int = 5) -> List[Dict]:
        """Get most common failure reasons"""
        
        failure_counts = defaultdict(int)
        failure_details = defaultdict(list)
        
        for report in reports:
            for failure in report.get("results", {}).get("failure_reasons", []):
                reason = failure.get("reason", "Unknown")
                reason_key = reason[:200] if len(reason) > 200 else reason
                failure_counts[reason_key] += 1
                failure_details[reason_key].append(failure.get("test_id", "unknown"))
        
        top_failures = []
        for reason, count in sorted(failure_counts.items(), key=lambda x: x[1], reverse=True)[:top_n]:
            top_failures.append({
                "reason": reason,
                "count": count,
                "affected_tests": list(set(failure_details[reason]))[:5]
            })
        
        return top_failures


if __name__ == "__main__":
    reporter = ReporterAgent()
    
    sample_results = [
        {"nodeid": "test_1", "outcome": "passed", "duration": 0.5},
        {"nodeid": "test_2", "outcome": "failed", "duration": 1.2, "call": {"longrepr": "AssertionError"}},
        {"nodeid": "test_3", "outcome": "passed", "duration": 0.3}
    ]
    
    report = reporter.generate_report(sample_results)
    
    print("\n=== Test Report ===")
    print(json.dumps(report["results"]["summary"], indent=2))
