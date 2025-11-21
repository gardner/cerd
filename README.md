# UN CERD Document Downloader

This project downloads "Info from Civil Society Organizations" documents from the UN CERD website.

## Features
- Extracts document links from the main session page.
- Organizes downloads by Country (e.g., `data/new_zealand/doc_1.pdf`).
- Navigates to document detail pages.
- Identifies and downloads documents with the following priority:
    1. English PDF
    2. English DOCX
    3. Any PDF
    4. Any DOCX
- Uses `curl_cffi` to impersonate a browser (Chrome) and handle potential bot detection.
- Manages dependencies with `uv`.

## Prerequisites
- Python 3.12+
- `uv` (Universal Python Package Installer and Manager)

## Installation

1. Clone the repository.
2. Install dependencies:
   ```bash
   uv sync
   ```

## Usage

### 1. Download Documents

To run the downloader:

```bash
uv run download.py
```

Documents will be downloaded to the `data/` directory, organized by country. The downloader supports PDF, DOCX, DOC, HTML, and other file types, with preference for English PDFs, followed by English DOCX, DOC, HTML, and other formats.

### 2. Summarize Documents

Run `main.py` to generate individual summaries for each document. This script detects the country from the directory structure and includes it in the summary context.

```bash
uv run main.py data
```

This will:
- Walk through `data/<country>/` directories.
- Convert PDF/DOCX files to Markdown.
- Generate a summary for each document using the LLM, saved as `<filename>.md`.

### 3. Generate Country Summaries

Run `summary.py` to generate an aggregated summary for each country.

```bash
uv run summary.py data
```

This will:
- Iterate through each country directory in `data/`.
- Collect all individual document summaries (`.md` files) for that country.
- Generate a `country_summary.md` file in each country's directory.

## Testing

To run the unit tests:

```bash
uv run pytest tests/test_download.py
```

## Project Structure

- `download.py`: Main script containing the scraping and downloading logic.
- `tests/`: Unit tests and fixtures.
- `data/`: Directory where downloaded documents are saved.
