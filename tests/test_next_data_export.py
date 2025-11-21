import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from analytics import export_metrics_json


def test_export_metrics_json_writes_dataset_metrics(tmp_path):
    data_root = tmp_path / "data"
    country_a = data_root / "alpha"
    country_b = data_root / "beta"

    for path in [
        country_a / "doc1.pdf",
        country_a / "doc1.md",
        country_b / "law.html",
    ]:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("x")

    output_dir = tmp_path / "out"
    output_path = export_metrics_json(data_root, output_dir)

    assert output_path.exists()
    payload = json.loads(output_path.read_text())

    assert payload["totals"]["countries"] == 2
    assert payload["totals"]["source_files"] == 2
    assert payload["totals"]["summary_files"] == 1

    # Countries are alphabetically sorted by name
    assert [c["name"] for c in payload["countries"]] == ["alpha", "beta"]

    alpha = payload["countries"][0]
    assert alpha["source_counts"]["pdf"] == 1
    assert alpha["summary_files"] == 1
    assert alpha["has_country_summary"] is False

    beta = payload["countries"][1]
    assert beta["source_counts"]["html"] == 1
    assert beta["summary_files"] == 0
    assert beta["has_country_summary"] is False
