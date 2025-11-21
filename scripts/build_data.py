import argparse
import logging
import sys
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from pipeline.extractors import extract_text
from pipeline.analyzer import Analyzer
from pipeline.aggregator import Aggregator
import json

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def main():
    parser = argparse.ArgumentParser(description="Build data pipeline: Extract -> Analyze -> Aggregate")
    parser.add_argument("--data-dir", type=Path, default=Path("data"), help="Source data directory")
    parser.add_argument("--raw-dir", type=Path, default=Path("data/processed/raw"), help="Intermediate raw text directory")
    parser.add_argument("--analysis-dir", type=Path, default=Path("data/processed/analysis"), help="Intermediate analysis directory")
    parser.add_argument("--output-dir", type=Path, default=Path("cerd/public/data"), help="Final JSON output directory")
    parser.add_argument("--skip-extract", action="store_true", help="Skip text extraction step")
    parser.add_argument("--skip-analyze", action="store_true", help="Skip LLM analysis step")
    parser.add_argument("--limit", type=int, default=None, help="Limit number of files to process")

    args = parser.parse_args()

    # 1. Extraction
    if not args.skip_extract:
        logger.info("Starting Extraction Phase...")
        if not args.data_dir.exists():
            logger.error(f"Data directory not found: {args.data_dir}")
            return

        args.raw_dir.mkdir(parents=True, exist_ok=True)

        count = 0
        for country_dir in args.data_dir.iterdir():
            if not country_dir.is_dir() or country_dir.name.startswith(".") or country_dir.name == "processed":
                continue

            out_country_dir = args.raw_dir / country_dir.name
            out_country_dir.mkdir(exist_ok=True)

            for file_path in country_dir.rglob("*"):
                if file_path.suffix.lower() not in [".pdf", ".docx", ".doc", ".html", ".htm"]:
                    continue

                try:
                    # Check if already extracted
                    out_file = out_country_dir / (file_path.name + ".json")
                    if out_file.exists():
                        continue

                    text = extract_text(file_path)
                    if text:
                        data = {
                            "source_file": str(file_path.relative_to(args.data_dir)),
                            "country": country_dir.name,
                            "text": text
                        }
                        out_file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
                        count += 1
                except Exception as e:
                    logger.error(f"Failed to extract {file_path}: {e}")
        logger.info(f"Extraction finished. Extracted {count} new files.")

    # 2. Analysis
    if not args.skip_analyze:
        logger.info("Starting Analysis Phase...")
        analyzer = Analyzer() # Will look for env var
        if not analyzer.api_key:
             logger.warning("Skipping analysis because GOOGLE_API_KEY is missing.")
        else:
            args.analysis_dir.mkdir(parents=True, exist_ok=True)
            processed = 0

            for country_dir in args.raw_dir.iterdir():
                if not country_dir.is_dir(): continue

                out_country_dir = args.analysis_dir / country_dir.name
                out_country_dir.mkdir(exist_ok=True)

                for file_path in country_dir.glob("*.json"):
                    if args.limit and processed >= args.limit: break

                    out_file = out_country_dir / file_path.name
                    if out_file.exists():
                        processed += 1
                        continue

                    try:
                        data = json.loads(file_path.read_text(encoding="utf-8"))
                        text = data.get("text")
                        if not text: continue

                        logger.info(f"Analyzing {file_path.name}...")
                        analysis = analyzer.analyze(text)

                        if analysis:
                            result = {
                                "source_file": data.get("source_file"),
                                "country": data.get("country"),
                                "analysis": analysis.model_dump()
                            }
                            out_file.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
                    except Exception as e:
                        logger.error(f"Analysis failed for {file_path}: {e}")

                    processed += 1
                if args.limit and processed >= args.limit: break
            logger.info("Analysis finished.")

    # 3. Aggregation
    logger.info("Starting Aggregation Phase...")
    aggregator = Aggregator(input_dir=args.analysis_dir, output_dir=args.output_dir)
    aggregator.load_data()
    aggregator.process()
    aggregator.save()
    logger.info("Pipeline complete.")

if __name__ == "__main__":
    main()
