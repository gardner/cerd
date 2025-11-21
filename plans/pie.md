# Next Steps & Pie in the Sky

## 1. Immediate Next Steps (The "Now")

We have the data pipeline (`src/pipeline`) ready to churn out JSON. The immediate goal is to get the **Next.js frontend** running and consuming this data.

### 1.1. Execute the Pipeline
- [ ] **Get an API Key**: You need a `GOOGLE_API_KEY` with access to Gemini 2.0 Flash.
- [ ] **Run Full Build**: `uv run scripts/build_data.py` to process all 96 documents.
- [ ] **Verify Output**: Ensure `cerd/public/data/` is populated with rich, real data.

### 1.2. Frontend Foundation (Next.js 15)
- [ ] **Initialize App**: Ensure `cerd/` is a valid Next.js 15 app.
- [ ] **Data Access Layer**: Create a simple utility to read the JSON files in Server Components.
    ```typescript
    // lib/data.ts
    import fs from 'fs/promises';
    import path from 'path';

    export async function getCountry(code: string) { ... }
    ```
- [ ] **Routing**: Set up the core routes:
    - `/` (Global Overview)
    - `/countries/[country]` (Country Dashboard)
    - `/themes/[theme]` (Theme Deep Dive)

### 1.3. Core Visualizations
- [ ] **Landing Page**: "The Big Picture" - Total submissions, top themes.
- [ ] **Country Profile**:
    - Bar chart of top themes.
    - List of extracted laws/events.
    - "Voices" section with quotes.

---

## 2. Pie in the Sky (The "Future")

Once the static site is beautiful and functional, we can add a "dynamic layer" that uses live LLMs and vector search.

### 2.1. "Ask the Data" (Semantic Search)
- **Concept**: A chat interface where users ask "What do CSOs say about police brutality in South America?"
- **Tech**:
    - **Vector Store**: Embed every paragraph using `text-embedding-004`. Store in a local vector DB (like LanceDB) or just a memory-mapped numpy array if small enough.
    - **RAG**: Retrieve relevant paragraphs -> Feed to LLM -> Generate answer with citations.

### 2.2. Dynamic "Explain This Chart"
- **Concept**: User hovers over a spike in a chart (e.g., "Hate Speech in 2024").
- **Action**: Click "Explain".
- **Tech**: The app sends the underlying data points + relevant text snippets to the LLM, which returns a 2-sentence explanation of *why* that spike exists.

### 2.3. On-the-Fly Comparisons
- **Concept**: "Compare the discourse on 'Housing' between New Zealand and Sweden."
- **Tech**: The system pulls the "Housing" quotes for both countries, and the LLM writes a comparative essay highlighting similarities (e.g., "both mention affordability") and differences (e.g., "NZ focuses on indigenous land, Sweden on migrant segregation").

### 2.4. Automated "Shadow Reports"
- **Concept**: A "Generate Report" button.
- **Tech**: The LLM synthesizes a full 5-page PDF report summarizing all submissions for a specific country or theme, formatted like a formal UN document.

### 2.5. Multilingual Access
- **Concept**: The entire site (including the extracted quotes) available in French, Spanish, Arabic, etc.
- **Tech**:
    - **UI**: Standard i18n.
    - **Content**: Use the LLM to translate the *extracted quotes* and summaries on demand (or pre-translated).

### 2.6. "Living" Knowledge Graph
- **Concept**: A visual network graph showing connections.
- **Nodes**: Countries, Themes, Laws, Organizations.
- **Edges**: "Mentioned in", "Caused by", "Opposed by".
- **Tech**: Use the LLM to extract *relationships* (triples) during the analysis phase, not just tags.
