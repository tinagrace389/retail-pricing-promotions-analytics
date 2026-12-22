"""Run: python3 -m pytest tests/  (or python3 tests/test_pipeline.py)"""
import json, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def run_pipeline():
    r = subprocess.run([sys.executable, "src/pipeline.py"], cwd=ROOT,
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    return r.stdout

def test_pipeline_and_quality():
    out = run_pipeline()
    assert "All quality checks passed" in out
    report = json.loads((ROOT / "outputs/quality_report.json").read_text())
    assert report and all(c["status"] == "PASS" for c in report)

def test_kpi_outputs_are_sane():
    run_pipeline()
    s = json.loads((ROOT / "outputs/kpi_summary.json").read_text())
    assert s["orders"] > 10000 and s["net_revenue"] > 0
    assert 0 < s["margin_pct"] < 100
    assert 0 <= s["promoted_revenue_pct"] <= 100
    for f in ["weekly_kpis.csv", "category_kpis.csv",
              "promo_effectiveness.csv", "monthly_kpis.csv"]:
        assert (ROOT / "outputs" / f).stat().st_size > 0

if __name__ == "__main__":
    test_pipeline_and_quality(); test_kpi_outputs_are_sane()
    print("2 tests passed")
