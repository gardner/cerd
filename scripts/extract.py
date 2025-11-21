import argparse
import json
import logging
from pathlib import Path
import sys

# Add the src directory to the python path so we can import the pipeline
sys.path.append(str(Path(__file__).parent.parent / "src"))

from pipeline.extractors import extract_text

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def main():
    parser = argparse.ArgumentParser(description="Extract text from source documents.")
    parser.add_argument("--data-dir", type=Path, default=Path("data"), help="Path to the data directory")
    parser.add_argument("--output-dir", type=Path, default=Path("data/processed/raw"), help="Path to save extracted text")
    args = parser.parse_args()

    if not args.data_dir.exists():
        logger.error(f"Data directory not found: {args.data_dir}")
        return

    args.output_dir.mkdir(parents=True, exist_ok=True)

    count = 0
    errors = 0

    # Iterate over country directories
    for country_dir in args.data_dir.iterdir():
        if not country_dir.is_dir() or country_dir.name.startswith("."):
            continue

        if country_dir.name == "processed": # Skip our output dir if it's inside data
            continue

        logger.info(f"Processing country: {country_dir.name}")

        # Create output country dir
        out_country_dir = args.output_dir / country_dir.name
        out_country_dir.mkdir(exist_ok=True)

        for file_path in country_dir.rglob("*"):
            if not file_path.is_file() or file_path.name.startswith("."):
                continue

            # Skip if it's already a processed file or metadata
            if file_path.suffix.lower() not in [".pdf", ".docx", ".doc", ".html", ".htm"]:
                continue

            try:
                text = extract_text(file_path)
                if text:
                    # Save as JSON to keep metadata if we want later, or just text for now
                    # Using JSON to handle special chars safely and potentially add metadata later
                    out_file = out_country_dir / (file_path.name + ".json")

                    data = {
                        "source_file": str(file_path.relative_to(args.data_dir)),
                        "country": country_dir.name,
                        "text": text
                    }

                    out_file.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
                    count += 1
                else:
                    logger.warning(f"No text extracted from {file_path}")
            except Exception as e:
                logger.error(f"Error processing {file_path}: {e}")
                errors += 1

    logger.info(f"Extraction complete. Processed {count} files with {errors} errors.")

if __name__ == "__main__":
    main()
