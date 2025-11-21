# UN CERD Narrative Engine

**Objective**: Transform unstructured Civil Society Organization (CSO) submissions into a dynamic, verifiable, and impactful digital narrative that holds states accountable for racial discrimination.

## Core Philosophy: "Static Foundation, Dynamic Intelligence"

We are building a lightning-fast, cost-effective static core (Next.js SSG) powered by deep offline analysis (LLM + ML), and then layering on advanced AI features (Vector Search, RAG) for deep research.

## Architecture

### 1. The Data Pipeline (Offline "Fact Engine")
A robust Python pipeline that transforms raw documents into structured JSON data.
*   **Ingestion**: Extracts text from PDF, DOCX, HTML.
*   **Analysis**: Uses **Gemini 2.0 Flash** to extract themes, entities (laws, events), and severity scores.
*   **Aggregation**: Compiles global stats, country profiles, and thematic indexes.

### 2. The Frontend (Next.js 15)
*   **Static Site Generation (SSG)**: Pre-renders 95% of content for instant load times.
*   **Visualization**: Interactive charts (Recharts) and complex timelines (D3.js).
*   **Intelligence Layer**: Future integration of Vector Search and RAG for "Chat with the Data".

## Getting Started

### Prerequisites
*   Python 3.12+
*   `uv` (Universal Python Package Installer and Manager)
*   Node.js 18+ (for the frontend)
*   `GOOGLE_API_KEY` (for the analysis pipeline)

### Installation

1.  Clone the repository.
2.  Install Python dependencies:
    ```bash
    uv sync
    ```

### Usage

#### 1. Run the Data Pipeline
The main build script orchestrates extraction, analysis, and aggregation.

```bash
# Process all documents
uv run scripts/build_data.py

# Run only specific steps
uv run scripts/build_data.py --skip-extract
uv run scripts/build_data.py --skip-analyze

# Test with a limit
uv run scripts/build_data.py --limit 5
```

Output data is generated in `cerd/public/data/`.

#### 2. Run the Frontend (Coming Soon)
Navigate to the `cerd/` directory and start the Next.js dev server.

```bash
cd cerd
npm install
npm run dev
```

## Roadmap

*   **Phase 1: Foundation (Current)**
    *   [x] Build Data Pipeline (Extract -> Analyze -> Aggregate)
    *   [ ] Initialize Next.js App
    *   [ ] Build "Global Pulse" Landing Page & Country Dashboards

*   **Phase 2: Semantic Discovery**
    *   [ ] Implement Vector Search ("Ask the Data")
    *   [ ] Add Network Graphs for thematic connections

*   **Phase 3: Interactive Intelligence**
    *   [ ] RAG-powered "Chat with the Data"
    *   [ ] Automated Shadow Report generation

## Project Structure

*   `src/pipeline/`: Core Python logic (Extractors, Analyzer, Aggregator).
*   `scripts/`: Orchestration scripts (`build_data.py`, etc.).
*   `data/`: Raw and processed data storage.
*   `cerd/`: Next.js frontend application.
*   `plans/`: detailed architectural plans and research.
