The Committee on the Elimination of Racial Discrimination (CERD) is the body of independent experts that monitors implementation of the Convention on the Elimination of All Forms of Racial Discrimination by its State parties.

All States parties are obliged to submit regular reports to the Committee on how the rights are being implemented. States must report initially one year after acceding to the Convention and then every two years. The Committee examines each report and addresses its concerns and recommendations to the State party in the form of “concluding observations”.

In addition to the reporting procedure, the Convention establishes three other mechanisms through which the Committee performs its monitoring functions:

- the early warning procedure;
- the examination of inter-state complaints; and
- the examination of individual complaints.

The Committee also publishes its interpretation of the content of human rights provisions, known as general recommendations (or general comments), and organizes thematic discussions.

The Committee meets in Geneva and normally holds three sessions per year consisting of three-four-three weeks per year.

## The work of the Committee

The International Convention on the Elimination of All Forms of Racial Discrimination, the periodic review by CERD, and the actions taken by the States parties to fulfil their obligations have had wide-ranging, positive results over the years. These include:

- Amendments to national constitutions to include provisions prohibiting racial discrimination;
- Systematic reviews of existing laws and regulations to amend those which perpetuate racial discrimination, or the passing of new laws to satisfy the requirements of the Convention;
- Amendments to the law at the suggestion of CERD;
- Making racial discrimination a punishable offence;
- Legal guarantees against discrimination in justice, security, political rights, or access to places intended for use by the general public;
- Educational programmes;
- Creation of new agencies to deal with problems of racial discrimination and to protect the interests of indigenous groups;
- Consulting CERD in advance about planned changes in the law or administrative practices.

Because States parties are answerable for their policies on racial discrimination in an international forum, this brings national law and practices into line with the Convention. Over the years, CERD and States parties have established a relationship of mutual trust; the recommendations and requests the Committee makes are generally given serious consideration.

---

Many "Civil Society Organizations" have made written submissions to CERD. We have downloaded all of these submissions and now we want to analyse them, extract key themes and ideas, and extract references to any new legislation or political events that require further research. We want to present this data in an info website with charts and graphs and text that tells a story about what is happening in the world right now from the perspective of these "Civil Society Organizations".

What are some ways we could process and present the data? Can we use classical machine learning, LLM APIs (like OpenAI), or other tools to help tell a story about the submissions?

---

You basically have a big, structured-ish story of “what civil society is yelling into the CERD void,” and your job is to turn that into something humans can browse, explore, and argue about.

I’ll break this into:

1. How to *process* the submissions
2. How to *analyze* them (classical ML + LLMs)
3. How to *present* them on an info site so it actually tells a story

---

## 1. Shape the corpus first

Before we get fancy:

* **Extract text + metadata**

  * From each PDF/Docx:

    * Text
    * Country, region
    * Year / CERD session
    * Organization name / type
    * Language
  * Store it in a DB (Postgres) with one row per submission, plus maybe a child table for paragraphs/sections.

* **Segment the text**

  * Break into **paragraphs or sections**; your units of analysis can be:

    * Whole-document (big-picture themes)
    * Paragraph/section (fine-grained issues, events, law references)

* **Handle languages**

  * Either:

    * Keep original language + embeddings that are multilingual, or
    * Translate to English once (LLM or MT) and store `original_text` + `translated_text`.

This gives you a clean substrate to do all the fun stuff.

---

## 2. Analysis: classical ML + LLMs working together

Think of it as layers:

### 2.1 Theme discovery (unsupervised)

Goal: “What are CSOs talking about, without pre-imposing categories?”

**Classical options:**

* **TF–IDF + LDA / NMF topic models**

  * Pros: cheap, reproducible, easy to re-run.
  * You get topics as lists of words:

    * Topic 1: *“police, detention, arrest, torture, custody”* → “Police violence and abuse in detention”
    * Topic 2: *“land, indigenous, ancestral, mining, consultation”* → “Indigenous land rights and extractive industries”

* **Embedding-based clustering**

  * Use sentence/paragraph embeddings (e.g. OpenAI `text-embedding-3-large` or an open-source multilingual model).
  * Cluster with **UMAP + HDBSCAN** or k-means.
  * This can be per-paragraph, so you’ll see more granular topics.

**LLM assist:**

* Feed each topic/cluster’s top terms or sample paragraphs into an LLM and ask:

  > “Give this cluster a short label and 2–3 sentence description.”

* You now have **human-readable themes** like:

  * “Racial profiling and policing”
  * “Barriers to accessing justice for migrants”
  * “Hate speech and online platforms”
  * “Discrimination in housing allocation”, etc.

These become your “top-level filters” on the website.

---

### 2.2 Structured tagging against a schema

Unsupervised themes are cool, but CERD already gives you a **normative frame**: the Convention, state obligations, protected groups, etc.

You can define a schema like:

* **Issue types**: policing, education, housing, employment, health, citizenship, migration, digital rights, etc.
* **Groups mentioned**: indigenous peoples, Roma, Afro-descendants, migrants, refugees, religious minorities, etc.
* **Rights / Convention articles**: Article 2 (obligations), 4 (hate speech/organizations), 5 (civil, political, economic, social, cultural rights), 6 (effective remedies), etc.
* **Requested actions**: adopt new law, amend existing law, train police, ensure data collection, create independent commission, etc.

Then:

#### Option A: classical ML

* Annotate a few hundred paragraphs manually.
* Train **multi-label classifiers** (e.g. logistic regression or linear SVM on TF–IDF, or a small fine-tuned transformer) to predict:

  * Issues
  * Groups
  * Articles
  * Requested action types

Pros: transparent, cheap to scale, deterministic.
Cons: more upfront labeling.

#### Option B: LLM zero-shot / few-shot

Prompt something like:

> Given this paragraph, return JSON with:
>
> * `issues`: list of tags from {policing, education, ...}
> * `groups`: list of tags from {indigenous, migrants, ...}
> * `articles`: list of Convention articles {2, 4, 5c, 5d, ...}
> * `requested_actions`: free-text summary of what the CSO is asking the State to do

You can either:

* Use that directly, or
* Use it as **weak labels** to then train a simpler classifier.

A hybrid that works well in practice: LLM for initial labels, human spot-checking for quality, simple model for cheap batch tagging.

---

### 2.3 Extract references to legislation and political events

This is your “Law & politics radar.”

You want to detect:

* **Specific laws & bills**: “Law No. 1234 on Public Security”, “Draft Anti-Terrorism Bill”, “Act on Nationality and Immigration”, etc.
* **Institutions**: Constitutional Courts, National Human Rights Institutions, ministries, agencies.
* **Events**: elections, referendums, court decisions, riots, major protests, coups, peace agreements.

You can combine:

1. **Rule-based / regex / patterns**

   * Look for things like `Law No.`, `Act`, `Code`, `Decree`, `Bill`, etc.
   * Good for low-hanging fruit.

2. **NER (Named Entity Recognition)**

   * Use spaCy / Hugging Face models or a custom fine-tuned NER to detect:

     * `LAW`, `ORG`, `EVENT`, `DATE`, `GPE` (countries / cities).
   * Link **law mentions** to the **country** via metadata.

3. **LLM extraction**

   * Prompt per paragraph or per document:

     > Extract all references to laws, decrees, bills, constitutional provisions, or major political events.
     > For each, return:
     >
     > * `quote`
     > * `law_or_event_name`
     > * `country`
     > * `approx_date_or_period`
     > * `issue_type` (e.g. policing, migration)
     > * `concern` (1–2 sentence summary)

   * Store this as structured JSON in your DB.

Down the line, you can build a **“Legislation Explorer”** where users filter by country, year, issue, and see what CSOs are flagging.

---

### 2.4 Summaries: building “story bricks”

For each **document**, you can ask an LLM to generate:

* A **short summary** (3–5 bullets)
* A **page-ready paragraph** (“This submission highlights…”)
* A **structured record**:

  * Main issues
  * Main groups
  * Main recommendations
  * Tone (e.g. critical, cautiously positive, mixed)

Then, at higher levels:

* **Per country, per review cycle**:

  * Ask the LLM to summarize *across* all CSO submissions:

    * “What are the 3–5 main patterns civil society raises about [Country] in this cycle?”
* **Per theme (e.g. “police discrimination”)**:

  * Aggregate all relevant paragraphs; give a *sample* (don’t dump everything) and ask:

    > “Summarize the main concerns raised about racial discrimination in policing across all countries from 2020–2024. Highlight emerging patterns and any notable regional differences.”

These become your “story bricks” you place on different views of the website.

To keep hallucinations under control: always pass *actual quotes* or *counts* in the context, and ask the LLM to **only** summarise what it sees.

---

## 3. Presenting it on an info website

Now, how do you turn this into something a normal human can explore without losing their mind?

Think in terms of **views**.

### 3.1 Global overview page

* Big picture stats:

  * Number of submissions
  * Time span
  * Number of countries / regions
* High-level **theme distribution**:

  * Bar chart or treemap of issues: policing, education, housing, migration, hate speech, etc.
* **World map**

  * Color shading by:

    * Number of CSO submissions
    * Diversity of issues
    * Share mentioning serious violations (e.g. violence, killings, arbitrary detention)

Short LLM-written narrative:

> “Civil society organizations most frequently raise concerns about policing and access to justice, especially in [region]. Issues concerning migrants and refugees have increased steadily since [year]…”

You can recompute that narrative periodically, grounded in your aggregated stats.

---

### 3.2 Country view

For each State party:

* **Header summary**:

  * 2–3 paragraph story of what CSOs are saying about this country.
* **Top themes (local chart)**:

  * Bar chart: % of submissions mentioning each issue.
* **Timeline**:

  * When did which issues spike?
* **Groups mentioned**:

  * Treemap or stacked bar: indigenous, migrants, Afro-descendants, Roma, etc.
* **Law & events panel**:

  * Cards listing:

    * “Draft National Security Law (2021): criticized for vague definitions and broad police powers.”
    * “Amendment to Immigration Act (2022): alleged discrimination against non-European migrants.”

Include **direct quotes** from submissions as “pull quotes” beside the charts to keep it grounded.

---

### 3.3 Theme / issue explorer

Think of pages like:

* “Policing and racial discrimination”
* “Racial discrimination in housing”
* “Algorithmic and digital discrimination” (if it shows up enough)
* “Indigenous land rights”, etc.

For each theme:

* Global chart: which regions/countries mention this most.
* Trend line over time.
* Co-occurring issues (e.g. policing + migration; housing + segregation).
* Groups most affected in this theme.

LLM narrative:

> “Concerns about racial discrimination in policing often intersect with allegations of excessive use of force, arbitrary arrest, and lack of accountability. In [region], CSOs emphasise the disproportionate impact on [groups].”

---

### 3.4 Law & policy tracker

This is where your legal/event extraction shines.

* Filterable table or graph:

  * Columns: Country, Year, Law/Bill, Issue, CSO concern, Link to original submission.
* Sparkline chart showing **rate of new law references over time**.
* You could highlight:

  * Laws mentioned by *multiple* CSOs or across cycles → “high concern” flags.

This becomes catnip for researchers and journalists.

---

### 3.5 “Narratives & case stories” section

You can use LLMs to stitch together *case-style narratives*:

* “What are CSOs saying about racial discrimination in education in [region] since 2015?”
* “How have concerns about hate speech evolved since 2010?”

Each narrative:

* Starts with a summarizing paragraph
* Shows 2–3 key charts (trend, geography, groups)
* Includes curated short quotes from submissions
* Links to raw data for nerds like us

As long as you keep everything **grounded in actual counts and quotes**, you get rich storytelling without making shit up.

---

## 4. Tooling sketch

Very briefly, tech-stack-ish:

* **Storage & indexing**

  * Postgres (structured data, tags, JSON fields)
  * Maybe Elastic / OpenSearch for full-text search
  * Vector DB (Chroma/pgvector) for semantic search across paragraphs

* **Classical ML**

  * scikit-learn (TF–IDF, topic models, classifiers)
  * BERTopic if you want a ready-made topic modeling wrapper

* **LLMs**

  * OpenAI API or similar for:

    * Cluster labeling
    * Zero-shot classification / tagging
    * Extraction of laws/events to JSON
    * Summaries & narratives

* **NLP plumbing**

  * spaCy / HuggingFace for NER, sentence segmentation, language detection

* **Frontend**

  * Next.js for the site
  * Charts: Vega-Lite, Plotly, or ECharts
  * Map: something like Mapbox or a simple topojson map with d3

* **Pipelines**

  * Orchestrate with whatever you like (Dagster, Prefect, Airflow, plain old scripts + cron).
  * Store intermediate outputs (themes, tags, law references) in DB so you can regenerate views cheaply.

---

## 5. Conceptual guardrails

Since this is about racial discrimination and human rights, a few sanity checks:

* **Transparency**: clearly mark which parts are:

  * Direct quotes
  * Simple counts/plots
  * LLM-generated summaries / labels
* **Bias awareness**:

  * CSOs are not a random sample of society; note that in methodology.
* **Reproducibility**:

  * Keep versions of your models / prompts so you can say:

    * “These labels were generated with model X, prompt Y, on [date].”
* **Respect for voice**:

  * Don’t over-sanitize; include original wording where possible, especially for key quotes.

---

Short version: yes, you can absolutely mash classical ML, embeddings, and LLMs together into a pretty badass CERD civil-society observatory. Classical ML gives you stable patterns and counts; LLMs give you human-readable labels and stories; your frontend turns all that into a living map of what the world’s NGOs are worried about right now.
