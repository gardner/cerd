import argparse
import json
from collections import Counter
from pathlib import Path
from typing import Dict, Iterable


SOURCE_EXTENSIONS = {"pdf", "docx", "doc", "html", "htm"}


def _iter_country_dirs(root: Path) -> Iterable[Path]:
    for item in sorted(root.iterdir()):
        if item.is_dir() and not item.name.startswith("."):
            yield item


def collect_dataset_metrics(root: Path) -> Dict:
    """
    Walk the dataset directory and count source documents and summaries per country.
    """
    countries = []
    total_sources = 0
    total_summaries = 0

    for country_dir in _iter_country_dirs(root):
        source_counts = Counter({ext: 0 for ext in SOURCE_EXTENSIONS})
        summary_files = 0
        has_country_summary = False

        for path in country_dir.rglob("*"):
            if not path.is_file():
                continue

            ext = path.suffix.lower().lstrip(".")
            if ext in SOURCE_EXTENSIONS:
                source_counts[ext] += 1
                total_sources += 1
            elif ext == "md":
                if path.name == "country_summary.md":
                    has_country_summary = True
                summary_files += 1
                total_summaries += 1

        countries.append(
            {
                "name": country_dir.name,
                "source_counts": dict(source_counts),
                "summary_files": summary_files,
                "has_country_summary": has_country_summary,
            }
        )

    metrics = {
        "totals": {
            "countries": len(countries),
            "source_files": total_sources,
            "summary_files": total_summaries,
        },
        "countries": countries,
    }

    return metrics


def export_metrics_json(root: Path, output_dir: Path, filename: str = "dataset-metrics.json") -> Path:
    """
    Write dataset metrics to a JSON file suitable for consumption by the Next.js app.
    """
    output_dir.mkdir(parents=True, exist_ok=True)

    metrics = collect_dataset_metrics(root)
    output_path = output_dir / filename
    output_path.write_text(json.dumps(metrics, indent=2, sort_keys=True), encoding="utf-8")
    return output_path


def main():
    parser = argparse.ArgumentParser(
        description="Compute dataset metrics for visualization (source and summary counts per country)."
    )
    parser.add_argument(
        "directory",
        nargs="?",
        default="data",
        help="Root directory containing per-country folders (default: data)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Optional path to write metrics JSON. Defaults to stdout when omitted.",
    )
    args = parser.parse_args()

    metrics_root = Path(args.directory)
    if args.output:
        output_target = args.output
        if output_target.suffix == "":
            # Treat as directory when no suffix provided
            output_path = export_metrics_json(metrics_root, output_target)
        else:
            output_path = export_metrics_json(metrics_root, output_target.parent, filename=output_target.name)
        print(f"Wrote metrics to {output_path}")
        return

    metrics = collect_dataset_metrics(metrics_root)
    print(json.dumps(metrics, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
