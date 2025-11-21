# The CERD Narrative Engine: Strategic Blueprint

**Objective**: Transform unstructured Civil Society Organization (CSO) submissions into a dynamic, verifiable, and impactful digital narrative that holds states accountable for racial discrimination.

**Core Philosophy**: **"Static Foundation, Dynamic Intelligence."**
We build a lightning-fast, cost-effective static core (Next.js SSG) powered by deep offline analysis (LLM + ML), and then layer on advanced AI features (Vector Search, RAG) for deep research.

---

## I. The Architecture: Speed, Trust, and Scalability

### 1. The Stack
*   **Frontend**: **Next.js 15** (App Router).
*   **Rendering Strategy**: **Static Site Generation (SSG)** for 95% of content (Country profiles, Global stats). **Incremental Static Regeneration (ISR)** for periodic updates.
*   **Data Source**: Pre-computed **JSON** files (generated offline).
*   **Visualization**: **Recharts** (standard charts), **D3.js** (complex timelines/networks), **React-Simple-Maps** (choropleth).
*   **Styling**: **Tailwind CSS** for rapid, responsive design.

### 2. The Data Pipeline (Offline "Fact Engine")
*   **Ingestion**: `pdfplumber` / `python-docx` for text extraction.
*   **Chunking**: **Sliding Window** or **Hierarchical** chunking to preserve context (crucial for legal arguments).
*   **Analysis (Hybrid Approach)**:
    *   **Classical ML**: **BERTopic** / **LDA** for unsupervised thematic clustering (finding hidden patterns like "transnational police violence").
    *   **LLM (Gemini 2.0)**: **Structured Extraction** (JSON Mode) for:
        *   *Entities*: Laws, Events, Organizations.
        *   *Metadata*: Severity Score (1-7), Sentiment, Affected Groups.
        *   *Summaries*: Concise, bulleted executive summaries.
*   **Output**: A structured JSON "Database" committed to the repo or object storage.

---

## II. The User Experience: From Global Pulse to Granular Truth

### Phase 1: The Static Foundation (The "Must Haves")

#### 1. Landing Page: "The Global Pulse"
*   **Visual**: **World Choropleth Map** color-coded by **Discrimination Pressure Index (DPI)** (composite of severity + frequency).
*   **Hook**: "Urgency Ticker" scrolling high-severity alerts (e.g., "Emergency: New Anti-Migrant Law in Country X").
*   **Narrative**: "Scrollytelling" section explaining the year's major global themes (e.g., "The Rise of Digital Hate").

#### 2. Country Dashboard: "The Accountability Tracker"
*   **Timeline**: **D3.js Annotated Timeline** mapping *CSO Submission* -> *CERD Observation* -> *State Action* (New Law/Event). This proves impact.
*   **Thematic Bar Chart**: Top 5 issues (e.g., "Housing", "Police").
*   **Voices Section**: Carousel of direct, high-impact quotes extracted from submissions.

#### 3. Theme Deep Dive: "Transnational Patterns"
*   **Network Graph**: Nodes = Countries/CSOs, Edges = Shared Themes. Shows how "Indigenous Rights" connects struggles in Brazil, Canada, and Australia.
*   **Comparison View**: Side-by-side stats for selected countries on a specific theme.

---

## III. The Intelligence Layer: Unlocking Discovery (The "Pie in the Sky")

### Phase 2: Semantic Discovery (Vector Search)
*   **Tech**: **LanceDB** (local/embedded) or **Pinecone**.
*   **Feature**: **"Ask the Data" Search Bar**.
    *   *Old Way*: User searches "police".
    *   *New Way*: User searches "excessive force against peaceful protesters".
    *   *Result*: Finds relevant paragraphs even if they use different words (e.g., "law enforcement brutality").

### Phase 3: Interactive Intelligence (RAG & Live LLM)
*   **Feature**: **"Chat with the Data"**.
    *   User asks: "What are the specific recommendations for education in South America?"
    *   System: Retrieves chunks -> LLM synthesizes a cited answer.
*   **Feature**: **"Explain This Chart"**.
    *   User hovers over a spike in "Hate Speech".
    *   LLM explains: "This spike correlates with the introduction of Bill 123 in [Country] and subsequent protests."
*   **Feature**: **Automated Shadow Reports**.
    *   Generate a downloadable PDF summary for a specific query or country on the fly.

---

## IV. Implementation Roadmap

1.  **Foundation (Now)**:
    *   [x] Build Pipeline (Extract -> Analyze -> Aggregate).
    *   [ ] Initialize Next.js App.
    *   [ ] Create "Global Pulse" and "Country Dashboard" using static JSON.
2.  **Enhancement**:
    *   [ ] Add "Theme Deep Dive" and Network Graphs.
    *   [ ] Implement "Scrollytelling" elements.
3.  **Intelligence**:
    *   [ ] Embed text chunks (Vector Store).
    *   [ ] Add Semantic Search API.
    *   [ ] Build RAG Chat Interface.

---

## V. Key Metrics for Success
*   **Speed**: Sub-second page loads (thanks to SSG).
*   **Verifiability**: Every claim links back to a specific paragraph in a specific PDF.
*   **Accessibility**: Complex legal data becomes intuitive visual stories.
