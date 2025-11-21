import argparse
import json
import logging
import os
import sys
from pathlib import Path

# Add the src directory to the python path
sys.path.append(str(Path(__file__).parent.parent / "src"))

from pipeline.analyzer import Analyzer

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def main():
    parser = argparse.ArgumentParser(description="Analyze extracted text using LLM.")
    parser.add_argument("--input-dir", type=Path, default=Path("data/processed/raw"), help="Path to extracted text JSONs")
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed/analysis"), help="Path to save analysis results")
    parser.add_argument("--limit", type=int, default=None, help="Limit the number of files to process (for testing)")
    args = parser.parse_args()

    if not args.input_dir.exists():
        logger.error(f"Input directory not found: {args.input_dir}")
        return

    api_key = os.environ.get("GOOGLE_API_KEY")
    if not api_key:
        logger.error("GOOGLE_API_KEY environment variable not set.")
        return

    analyzer = Analyzer(api_key=api_key)
    args.output_dir.mkdir(parents=True, exist_ok=True)

    count = 0
    processed = 0

    # Iterate over country directories in input_dir
    for country_dir in args.input_dir.iterdir():
        if not country_dir.is_dir() or country_dir.name.startswith("."):
            continue

        logger.info(f"Analyzing documents for country: {country_dir.name}")

        # Create output country dir
        out_country_dir = args.output_dir / country_dir.name
        out_country_dir.mkdir(exist_ok=True)

        for file_path in country_dir.glob("*.json"):
            if args.limit and processed >= args.limit:
                break

            try:
                # Read extracted data
                data = json.loads(file_path.read_text(encoding="utf-8"))
                text = data.get("text", "")
                source_file = data.get("source_file", "")

                if not text:
                    logger.warning(f"No text found in {file_path}")
                    continue

                # Check if analysis already exists in output (optional, but good for resuming)
                out_file = out_country_dir / file_path.name
                if out_file.exists():
                    logger.info(f"Skipping {file_path.name}, already analyzed.")
                    processed += 1
                    continue

                logger.info(f"Analyzing {file_path.name}...")
                analysis = analyzer.analyze(text)

                if analysis:
                    # Save analysis result combined with metadata
                    result = {
                        "source_file": source_file,
                        "country": country_dir.name,
                        "analysis": analysis.model_dump()
                    }
                    out_file.write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
                    count += 1

                processed += 1

            except Exception as e:
                logger.error(f"Error analyzing {file_path}: {e}")

        if args.limit and processed >= args.limit:
            break

    logger.info(f"Analysis complete. Successfully analyzed {count} new documents.")

if __name__ == "__main__":
    main()
