from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from analytics import collect_dataset_metrics


def test_collect_dataset_metrics_counts_sources_and_summaries(tmp_path):
    # Country A with multiple source types and paired summaries plus a country summary
    country_a = tmp_path / "country_a"
    files_a = [
        country_a / "report1.pdf",
        country_a / "report1.md",
        country_a / "report2.docx",
        country_a / "report2.md",
        country_a / "country_summary.md",
    ]

    # Country B with a single html source and no summaries yet
    country_b = tmp_path / "country_b"
    files_b = [
        country_b / "noted_event.html",
    ]

    for file_path in files_a + files_b:
        file_path.parent.mkdir(parents=True, exist_ok=True)
        file_path.write_text("content")

    metrics = collect_dataset_metrics(tmp_path)

    assert metrics["totals"]["countries"] == 2
    assert metrics["totals"]["source_files"] == 3  # pdf + docx + html
    assert metrics["totals"]["summary_files"] == 3  # two doc summaries + country summary

    country_names = [c["name"] for c in metrics["countries"]]
    assert country_names == ["country_a", "country_b"]

    country_a_metrics = metrics["countries"][0]
    assert country_a_metrics["source_counts"] == {"pdf": 1, "docx": 1, "doc": 0, "html": 0, "htm": 0}
    assert country_a_metrics["summary_files"] == 3
    assert country_a_metrics["has_country_summary"] is True

    country_b_metrics = metrics["countries"][1]
    assert country_b_metrics["source_counts"] == {"pdf": 0, "docx": 0, "doc": 0, "html": 1, "htm": 0}
    assert country_b_metrics["summary_files"] == 0
    assert country_b_metrics["has_country_summary"] is False
