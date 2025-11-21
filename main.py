#!/usr/bin/env -S uv run --script
#
# /// script
# requires-python = ">=3.12"
# dependencies = ["openai", "markitdown[all]", "click", "transformers", "hf_transfer"]
# ///


import os
import sys
import time
from pathlib import Path

from markitdown import MarkItDown
import click
from pydantic import BaseModel
from transformers import AutoTokenizer
from openai import OpenAI

client = OpenAI(
  base_url = "https://integrate.api.nvidia.com/v1",
  api_key = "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"
)

CERD_BACKGROUND = Path("cerd.md").read_text()

CACHE_DIR = Path(__file__).parent / "cache"
CACHE_DIR.mkdir(parents=True, exist_ok=True)


tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen3-8B")


def generate(prompt: str, model: str = "qwen/qwen3-next-80b-a3b-instruct") -> str:
    """
    Generate a response from the model.
    """

    completion = client.chat.completions.create(
        model=model,
        messages=[
            {
                "role": "system",
                "content": "You are a helpful assistant that writes concise, well-structured Markdown summaries.",
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=0.2,
        top_p=0.7,
        extra_body={"chat_template_kwargs": {"thinking":True}},
    )

    return completion.choices[0].message.content



def count_tokens(text: str) -> int:
    """
    Count the number of tokens in the text.
    """
    return len(tokenizer.encode(text))

def convert_file_to_markdown(path: Path) -> str:
    """
    Use MarkItDown to convert any supported document to markdown text.
    """
    cache_path = CACHE_DIR / f"{path.name}.md"
    if cache_path.exists():
        try:
            print(f"🔍 Loading cached markdown from: {cache_path}")
            return cache_path.read_text()
        except Exception as e:
            print(f"💥 Failed to load cached markdown from: {cache_path}: {e}", file=sys.stderr)

    md = MarkItDown()
    # MarkItDown accepts a file path; result.text_content holds the markdown
    result = md.convert(str(path))
    cache_path.write_text(result.text_content or "")
    print(f"✅ Wrote cached markdown to: {cache_path}")
    return result.text_content or ""


class SubmitterAndOrganization(BaseModel):
  submitterName: str
  organizationName: str

def extract_submitter_and_organization(markdown_text: str, filename: str, model: str = "qwen/qwen3-next-80b-a3b-instruct") -> tuple[str, str]:
    """
    Extract the submitter name and organization name from the markdown text.
    """
    prompt = f"""
## Background

{CERD_BACKGROUND}

## Task

You are extracting submitter name and organization name from a document that was submitted to CERD from organizations around the world.

### Example 1

```markdown
Prepared by Associate Professor Donna Cormack
On behalf of the RIRI Research Programme
```

### Response 1

```json
{{ "submitterName": "Associate Professor Donna Cormack", "organizationName": "RIRI Research Programme" }}
```

### Example 2

```markdown
Drafted by Heather Came, Tim McCreanor on behalf of STIR.
```

### Response 2

```json
{{ "submitterName": "Heather Came and Tim McCreanor", "organizationName": "STIR" }}
```

### Example 3

```markdown
THE MĀORI LAW SOCIETY
...
With regards,

Natalie Coates I Tai Ahu
Tumuaki / Co-Presidents
14 July 2025

```

### Response 3

```json
{{ "submitterName": "Natalie Coates I Tai Ahu", "organizationName": "THE MĀORI LAW SOCIETY" }}
```

---

## Document

```markdown
{markdown_text}
```

---

Only respond in JSON format. Please extract the submitter name and organization name from the document now: /no_think
"""
    try:
        response = generate(prompt, model)
        submitter_and_organization = SubmitterAndOrganization.model_validate_json(response)

    except Exception as e:
        response = generate(prompt + "\n\nThe previous attempt failed due to error:\n\n{error: {e}}\n\nPlease try again:")
        submitter_and_organization = SubmitterAndOrganization.model_validate_json(response)

    return submitter_and_organization.submitterName, submitter_and_organization.organizationName


def summarize_markdown_with_ollama(markdown_text: str, filename: str, country_name: str) -> str:
    """
    Call Ollama qwen3:8b to summarize the markdown as markdown.
    """

    start_time = time.time()
    submitter_name, organization_name = extract_submitter_and_organization(markdown_text, filename)
    end_time = time.time()
    print(f"🧠 Extract submitter and organization took {end_time - start_time} seconds")
    print(f"Submitter name: {submitter_name}")
    print(f"Organization name: {organization_name}")
    print("--------------------------------")

    prompt = f"""

## Background

{CERD_BACKGROUND}

## Document

Country: {country_name}
Document name: {filename}

Document Content:

```markdown
{markdown_text}
````

---

## Task

Task:
- Produce a concise Markdown summary of the document.
- Include:
  - A clear title
  - Submitter name / Organization name (if provided)
  - A short overview (2–4 sentences)
  - Key points as bullet lists
  - Any important caveats, assumptions, or limitations
- Do NOT repeat the entire document; only summarize.

Please keep:
Submitter name: "{submitter_name}"
Organization name: "{organization_name}"


Please summarize the document now: /think
"""
    response = generate(prompt)

    return response

def process_file(path: Path, country_name: str):
    """
    Convert a single file to markdown with MarkItDown, then summarize with Ollama.
    Save the summary as <filename>.md next to the original.
    """
    target_md = path.with_suffix(".md")

    if target_md.exists():
        print(f"⏭️  Skipping (markdown summary already exists): {target_md}")
        return

    print(f"🧠 Converting & summarizing: {path}")

    try:
        start_time = time.time()
        doc_markdown = convert_file_to_markdown(path)
        end_time = time.time()
        print(f"🧠 MarkItDown took {end_time - start_time} seconds")
        num_tokens = count_tokens(doc_markdown)
        if num_tokens > 40_000:
            print(f"Number of tokens is too high: {num_tokens}")
            return

        print(f"💸💸💸 Number of tokens: {num_tokens}")
    except Exception as e:
        print(f"💥 MarkItDown failed for {path}: {e}", file=sys.stderr)
        return

    if not doc_markdown.strip():
        print(f"⚠️  No text extracted from: {path}")
        return

    start_time = time.time()
    summary = summarize_markdown_with_ollama(doc_markdown, path.name, country_name)
    end_time = time.time()
    print(f"🧠 Ollama summarization took {end_time - start_time} seconds")

    summary = summary.replace("```markdown", "").replace("```", "")

    target_md.write_text(summary, encoding="utf-8")
    print(f"✅ Wrote summary → {target_md}")


def walk_and_summarize(root: Path):
    """
    Walk a directory tree and process all .pdf and .docx files.
    """
    for dirpath, _, filenames in os.walk(root):
        for name in filenames:
            ext = Path(name).suffix.lower()
            if ext not in {".pdf", ".docx", ".doc", ".html", ".htm"}:
                print(f"⏭️  Skipping (not a supported file type): {name}")
                continue
            file_path = Path(dirpath) / name
            country_name = file_path.parent.name
            process_file(file_path, country_name)

@click.command()
@click.argument(
    "directory",
    type=click.Path(exists=True, file_okay=False, dir_okay=True, path_type=Path),
    required=False,
    default=None,
)
def main(directory: Path | None):
    """
    Convert PDF and DOCX files to markdown and summarize them using Ollama.

    If DIRECTORY is not provided, the current working directory will be used.
    """
    if directory is None:
        root_dir = Path.cwd()
    else:
        root_dir = directory.resolve()

    if not root_dir.exists():
        click.echo(f"❌ Directory does not exist: {root_dir}", err=True)
        sys.exit(1)

    click.echo(f"🔍 Scanning directory: {root_dir}")
    walk_and_summarize(root_dir)


if __name__ == "__main__":
    main()

