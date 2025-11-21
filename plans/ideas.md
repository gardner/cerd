# Ideas on Visualization of UN CERD Submission Data

1. **Core processing ideas** – what you precompute into JSON
2. **Storytelling views / visual patterns** – how that shows up on the site
3. **Stretch goals with vector store + live LLM** – the “if we had real-time magic” layer

---

## 1. Core processing ideas (all offline → JSON)

Think of each item as: **how we process the submissions → what JSON we produce**.

### 1.1 Issues / themes

* **Process**

  * Cluster paragraphs into themes (policing, housing, education, migration, hate speech, prisons, indigenous land rights, etc.).
  * Count:

    * # of submissions mentioning each theme
    * # of countries
    * Co-occurrence with other themes.
* **JSON**

  * `themes.json` with per-theme:

    * `name`, `description`
    * `submission_count`, `country_count`
    * `co_occurring_themes` array
    * representative paragraph IDs / quote snippets.

---

### 1.2 Affected groups

* **Process**

  * Tag each paragraph with groups: indigenous peoples, migrants, refugees, Roma, Afro-descendants, specific religious minorities, etc.
* **JSON**

  * `groups.json` with:

    * group → `submission_count`, `countries`, top associated themes
  * Matrix data: `group_theme_matrix.json` (group × theme counts).

---

### 1.3 Types of harms / domains

* **Process**

  * Tag harms/domains: policing, courts, education, housing, employment, health, nationality/citizenship, digital rights, etc.
* **JSON**

  * `harms.json`
  * `harm_group_matrix.json` (harm × group)
  * `harm_theme_matrix.json` (harm × theme).

---

### 1.4 Types of asks / remedies

* **Process**

  * Tag what CSOs are *asking* for:

    * pass new law, amend law, repeal law, data collection, training, independent commission, reparations, resource allocation, etc.
* **JSON**

  * `remedies.json` with:

    * remedy type → counts by theme and by group
  * `country_remedies.json`: for each country, list of requested remedies with counts.

---

### 1.5 Law and political event extraction

* **Process**

  * Extract references to:

    * Laws, bills, decrees
    * Court decisions
    * Elections / referendums / protests / conflicts.
* **JSON**

  * `laws_events.json` with entries:

    * `id`, `country`, `name`, `approx_date`, `issue_tags`, `severity`, `quotes[]`
  * Link back to paragraphs: `paragraph_id`s.

---

### 1.6 Severity / urgency scoring

* **Process**

  * Score paragraphs or submissions on:

    * Severity of allegation (discrimination → violence → killings, etc.)
    * Systemic vs isolated.
  * You can keep it simple: low / medium / high, or a 1–5 scale.
* **JSON**

  * `severity_distribution.json`
  * Include `severity` field per theme, per country, per law.

---

### 1.7 Systemic patterns & intersectionality

* **Process**

  * Detect:

    * Where multiple harms + multiple groups intersect (e.g. “indigenous children” + “education” + “health”).
    * When discrimination is described as structural/systemic.
* **JSON**

  * `intersections.json`:

    * triplets like (group, harm, theme) with counts.
  * Mark some intersections as “notable” based on thresholds.

---

### 1.8 Representative paragraphs & quotes

* **Process**

  * For each:

    * theme
    * group
    * country
  * Pick 3–10 “representative” paragraphs (by centrality in embedding space, or just random within filters).
* **JSON**

  * `paragraphs.jsonl` (or `paragraphs_by_id.json`) holding:

    * `id`, `country`, `theme_tags`, `group_tags`, `harm_tags`, `severity`, `text`.
  * Reference these IDs from other JSON files.

---

### 1.9 Country-level aggregates

* **Process**

  * For each State:

    * Theme frequencies
    * Groups mentioned
    * Harms mentioned
    * Laws/events mentioned
    * Overall “profile” for this year.
* **JSON**

  * `countries/index.json` – list of countries with key metrics.
  * `countries/[code].json` – detailed dashboard data for each country.

---

### 1.10 Global overview numbers

* **Process**

  * Once across the whole corpus:

    * total submissions, total CSOs, total countries
    * distribution of themes, harms, groups
    * share of submissions mentioning high-severity harms.
* **JSON**

  * `overview.json` with everything the landing page needs.

---

## 2. Visual + storytelling patterns (mostly static, JSON-fed)

Now how to turn those JSON bricks into something 3Blue1Brown-ish or FiveThirtyEight-ish.

### 2.1 Landing “thesis” page – the big picture

**Goal:** hook the user with the main story of this year.

* **Hero visual:**

  * “If you had 100 civil society submissions this year…”

    * X talk about policing
    * Y talk about migrants & refugees
    * Z mention hate speech
  * Could be a stacked bar, waffle chart, or “100 little people” grid.
* **Story beats (scrollytelling):**

  1. Start with the 100-submissions view.
  2. Scroll: focus on 1 issue (e.g. policing) and show geographic spread.
  3. Scroll: reveal affected groups within that issue.
  4. Scroll: show how often those are linked to specific laws or events.
* All of this can be driven by `overview.json` + `themes.json` + `groups.json`.

---

### 2.2 “Issue atlas” page

**Goal:** let people explore issues like an atlas, not a table.

* Card grid of themes:

  * Each card: name, 1-line description, count of submissions, #countries, severity badge.
* Clicking a card → theme page (below).
* Visual pattern:

  * Treemap or bubble chart: bubble size = submission count, color = average severity.

---

### 2.3 Theme pages (“Policing”, “Housing”, etc.)

**Goal:** deep-dive into one issue.

Each theme page shows:

* **Headline statement** (precomputed summary):
  “This year, CSOs raised concerns about racial discrimination in policing in 24 countries, often highlighting excessive force, racial profiling, and lack of accountability.”
* **Charts:**

  * Bar chart: top countries by submission count for this theme.
  * Group × harm matrix (heatmap): which groups are affected, and in what domains.
  * Severity bar: share of low/medium/high severity mentions.
* **Quotes section:**

  * Strip of representative quotes as cards – pull from `paragraphs.json` for this theme.
* **Law/event panel:**

  * List of highlighted laws/events related to this theme, from `laws_events.json`.

All static; all backed by JSON.

---

### 2.4 Country “spotlight” pages

**Goal:** how does this year look from the perspective of one State?

Per-country page:

* **Country header:**

  * Basic stats: number of CSO submissions, number of CSOs, themes mentioned.
* **Charts:**

  * Top themes bar chart.
  * Groups mentioned (treemap or radial chart).
  * Harm types (stacked bar – policing vs housing vs education, etc.).
* **Law & policy cards:**

  * For each law/event: short description + which groups/themes it affects + quote.
* **“Voices” section:**

  * Selected paragraphs, with colored tags for theme/group/harm.

Again, this all comes from `countries/[code].json` + global matrices.

---

### 2.5 Groups & harms matrix (“Who is facing what?”)

**Goal:** instantly show intersectionality this year.

* **Primary visual:**

  * Heatmap where rows = groups, columns = harms/domains.
  * Cell intensity = # of submissions mentioning that combo.
* **Supporting story:**

  * Text: “Indigenous peoples and Roma communities appear most frequently in submissions about land and housing, while migrants and refugees dominate concerns in detention and border control.”
* **UI:**

  * Click a cell → side panel with:

    * Short summary
    * Top 3 countries for that intersection
    * 2–3 representative quotes.

All of this can be fully static: the cell click just filters already-loaded JSON, or you pre-generate per-intersection detail in `intersections.json`.

---

### 2.6 Law & policy radar

**Goal:** highlight the legal and political machinery behind the harms.

* **Table + cards:**

  * A sortable table of laws/events:

    * Country, name, year, issue, severity, #CSOs mentioning it.
* **Visuals:**

  * Bar chart of:

    * “Top 10 most-cited laws or bills”
  * Maybe a small network diagram:

    * Nodes: laws, themes, groups
    * Edges: mentions; thickness = how often they co-occur.
* **Story angle:**

  * Callout cards like “This year’s flashpoints” using high-severity laws/events.

All precomputed: no live search needed.

---

### 2.7 “Patterns of discrimination” explainer

**Goal:** more 3Blue1Brown vibe: explain abstract concepts with visuals.

Could be largely conceptual but still data-backed:

* Animated step-by-step graphics showing:

  * How individual incidents (paragraphs) roll up into themes.
  * How themes connect across groups and harms.
* e.g. show points (paragraphs) clustering into blobs (themes) → thickening where multiple groups/harm types intersect.
* Use:

  * Simplified graph of paragraph nodes and tag edges.
  * You can precompute a “toy” subset just for explainers in JSON.

This is where you lean into visual intuition, not raw counts.

---

### 2.8 “Methodology & caveats” story

Not sexy, but important:

* Flow diagrams:

  * From “CSO submission” → “text extraction” → “tagging” → “themes”.
* Show how many paragraphs were tagged, how often tags were ambiguous, etc.
* Clarify:

  * This is not a polling survey.
  * CSOs are not representative of entire populations.
* All static, but it builds trust in the rest of the site.

---

### 2.9 “Browse the voices”

**Goal:** give people a way to read the actual words, but guided.

* Grid/list of quote cards:

  * Each card: short excerpt, country, tags.
* Filter controls (URL params) for:

  * Country, theme, group, harm, severity.
* Implementation can be:

  * RSC: page loads a filtered subset based on URL params.
  * Or a single JSON dataset per filter dimension, if you want to keep it super static.

---

## 3. Stretch features with vector store + real-time LLM

Now the “if we strap a jet engine on this thing” section.

These features *require* or strongly benefit from:

* A vector index over paragraphs (and maybe laws/summaries).
* An LLM API callable at runtime.

### 3.1 “Ask the submissions” Q&A

* Sidebar chat or dedicated page where users can ask:

  * “How do CSOs describe discrimination in policing in Latin America this year?”
  * “What do submissions say about hate speech online?”
* Flow:

  * Take user question, parse filters (e.g. region/theme).
  * Query vector store for relevant paragraphs.
  * LLM composes answer with citations.
* This is the classic semantic search + summarization.

---

### 3.2 Dynamic “explain this chart” tooltips

* Hover over a bar or cell → small “Explain” button.
* On click:

  * Send the underlying stats + a few related paragraphs to the LLM.
  * Get back a concise explanation like:

    > “This cell is high because three submissions from Country X detail repeated police raids in Roma neighbourhoods, often linked to drug search operations.”
* This lets users get narrative context *per visual element* without pre-writing every explanation.

---

### 3.3 “Find similar paragraphs” explorer

* User clicks on a quote they find interesting.
* UI shows:

  * “Show me similar voices”
* Behind the scenes:

  * Use the paragraph’s embedding to query nearest neighbors in vector store.
* LLM can then:

  * Summarize “what these similar paragraphs have in common”.
* This becomes a “rabbit hole mode” for researchers.

---

### 3.4 On-the-fly comparison narratives

* UI: user selects two countries and one theme:

  * “Compare [Country A] and [Country B] on [policing].”
* Backend:

  * Filter in vector store to that theme and those countries.
  * LLM generates a comparison:

    * similarities
    * differences
    * notable laws/events in each.
* You can show:

  * The LLM’s text.
  * A set of citations so users can inspect the raw paragraphs.

---

### 3.5 User-defined “mini reports”

* Allow users to define custom filters:

  * region, group, harm, severity.
* Click “Generate 1-page brief”.
* LLM:

  * Takes a bundle of paragraphs + global stats for those filters.
  * Writes a short report:

    * “In this year’s submissions, CSOs in [region] raised concerns about [issue] affecting [groups]. Key patterns included…”
* Could export as Markdown/PDF for human rights nerds.

---

### 3.6 Free-text law/event lookup

* Input box: “Search for a law or event name”.
* System:

  * Vector search over law/event descriptions and raw paragraphs.
  * LLM:

    * Consolidates what CSOs say about it.
    * Clarifies:

      * which groups it affects
      * how it’s criticized.
* Great for journalists and advocates who come in with specific legal names.

---

### 3.7 Multilingual queries

* Let users ask questions in any UN language.
* LLM:

  * Translates the query
  * Or you use multilingual embeddings to search directly.
* Answer in the query language.
* This adds accessibility without touching your static visuals.

---

### 3.8 Guided tutorial chat

* Little coach bot in a corner:

  * “Help me understand how this site works.”
* LLM:

  * Answers based on a set of docs describing:

    * your methodology, visuals, and caveats.
* Could also:

  * Suggest “Try exploring policing in X region” based on what the user has clicked on.

---

## TL;DR

* **Static core:**

  * Run all the heavy NLP/LLM stuff offline.
  * Emit tidy JSON for: themes, groups, harms, laws/events, intersections, country aggregates, representative quotes, and global stats.
  * Use Next.js RSC to stitch that into:

    * a story-driven landing page
    * issue atlas
    * theme pages
    * country spotlights
    * group × harm matrix
    * law & policy radar
    * “voices” browser.

* **Stretch / deluxe mode (vector + LLM at runtime):**

  * Semantic Q&A over submissions
  * “Explain this chart” per visual
  * Similar-paragraph explorer
  * Dynamic comparisons and custom briefs
  * Free-text law lookup
  * Multilingual querying
  * Guided tutorial chat.

That combo gives you a site that *already works* as a static storytelling artifact, and can gradually level up into a living, question-answering research tool once you’re ready to bring the vector store and live LLMs into the mix.
