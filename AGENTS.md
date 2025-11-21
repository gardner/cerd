# Repository Guidelines

## Project Structure & Module Organization
- Core scrapers live in `download.py`; summaries and LLM orchestration are in `main.py` and `summary.py`.
- `data/` stores downloaded source files grouped by country (`data/<country>/doc.pdf`); keep large artifacts out of git.
- `cache/` holds MarkItDown outputs to speed re-runs; safe to delete locally.
- Tests sit in `tests/` with HTML fixtures under `tests/fixtures/`; extend here when adding parsing logic.
- `plans/` can capture work notes; `cerd.md` provides background context for summaries.

## Build, Test, and Development Commands
- Install deps with `uv sync` (Python 3.12+).
- Never run `python` or `python3` directly; always go through `uv run ...` so the pinned environment and deps load (e.g., `uv run main.py ...`, `uv run pytest ...`).
- Run the downloader: `uv run download.py` — fetches Civil Society docs into `data/`.
- Summarize documents: `uv run main.py data` — converts supported files to Markdown and writes per-file summaries next to sources.
- Aggregate country summaries: `uv run summary.py data`.
- Targeted tests: `uv run pytest tests/test_download.py` (extend to `uv run pytest tests` as coverage grows).

## Coding Style & Naming Conventions
- Follow PEP 8: 4-space indentation, descriptive snake_case for functions/variables, UpperCamelCase for classes.
- Prefer `pathlib.Path` for file paths (existing tests rely on it) and `BeautifulSoup` for HTML parsing.
- Keep functions side-effect-aware (filesystem/network) and return explicit values; add minimal, purposeful comments for non-obvious logic.
- Use f-strings for logging/prints and avoid hard-coded magic strings; pull shared constants near the top of a file.

## Testing Guidelines
- Use `pytest` with test modules named `test_*.py`; keep fixtures under `tests/fixtures/` to mirror real CERD pages.
- When changing scraping priority/URLs, add regression cases that cover language/type selection and error handling.
- For download routines, mock network calls (`@patch('download.session')`) to keep tests offline and deterministic.

## Commit & Pull Request Guidelines
- Write concise, present-tense commit messages (e.g., `Add HTML parser fallback`); scope one concern per commit.
- PRs should state intent, notable implementation choices, and test commands run; link issues if applicable.
- Include screenshots or sample output when UI/textual changes affect generated summaries or download structure.

## Security & Data Handling
- Do not commit API keys or large downloaded documents; keep secrets in local env and sanitize before sharing logs.
- Respect rate limits on UN endpoints; throttle as needed and retry politely rather than hammering the service.
