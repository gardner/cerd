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

def count_tokens_in_country_summaries(country_dir: Path) -> tuple[int, int, str]:
    """
    Read all .md summary files in the country directory and count tokens in the concatenated content.

    Returns:
        tuple[int, int, str]: (total_tokens, num_files, concatenated_content)
    """
    md_files = []
    # We only look in the specific country directory, not recursively walking the whole tree if we call this per country
    # But os.walk is fine if we just want to find files in that dir.
    for dirpath, _, filenames in os.walk(country_dir):
        # Skip cache directory
        if "cache" in Path(dirpath).parts:
            continue

        for name in filenames:
            if name.endswith(".md"):
                file_path = Path(dirpath) / name
                # Only include .md files that have a corresponding .pdf or .docx
                # (these are the generated summaries)
                base_name = file_path.stem
                parent = file_path.parent
                if (parent / f"{base_name}.pdf").exists() or \
                   (parent / f"{base_name}.docx").exists() or \
                   (parent / f"{base_name}.doc").exists() or \
                   (parent / f"{base_name}.html").exists() or \
                   (parent / f"{base_name}.htm").exists():
                    md_files.append(file_path)

    if not md_files:
        # This might be noisy if a country has no docs, but okay
        # print(f"⚠️  No summary .md files found in {country_dir}")
        return 0, 0, ""

    print(f"📄 Found {len(md_files)} summary files in {country_dir.name}")

    all_content = []
    for md_file in sorted(md_files):
        try:
            content = md_file.read_text(encoding="utf-8")
            all_content.append(content)
            # print(f"  ✓ Read {md_file.name}")
        except Exception as e:
            print(f"  ✗ Failed to read {md_file}: {e}", file=sys.stderr)

    concatenated = "\n\n---\n\n".join(all_content)
    total_tokens = count_tokens(concatenated)

    return total_tokens, len(md_files), concatenated

def summarize_country(markdown_text: str, country_name: str) -> str:
    """
    Summarize the markdown text for a specific country.
    """
    prompt = f"""

## Background

{CERD_BACKGROUND}

## Country: {country_name}

## All Summaries

```markdown
{markdown_text}
````

You are summarizing a collection of summaries of documents that were submitted to CERD from organizations in {country_name}.

Please include:

- Key points as bullet lists
- Any important caveats, assumptions, or limitations
- Any recommendations
- Any follow-up actions
- Any next steps
- Any Calls to Action

Please summarize the summaries for {country_name} now: /think
"""
    return generate(prompt)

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

    click.echo(f"🔍 Scanning directory for countries: {root_dir}")

    # Iterate over subdirectories in the root directory
    for item in root_dir.iterdir():
        if item.is_dir() and not item.name.startswith(".") and item.name != "cache":
            country_dir = item
            country_name = item.name
            click.echo(f"\n🌍 Processing country: {country_name}")

            total_tokens, num_files, concatenated = count_tokens_in_country_summaries(country_dir)

            if num_files == 0:
                click.echo(f"  ⚠️  No summaries found for {country_name}")
                continue

            click.echo(f"  📊 Token Count: {total_tokens:,} (from {num_files} files)")

            summary = summarize_country(concatenated, country_name)
            # click.echo(f"  🔍 Summary: {summary[:100]}...") # Print first 100 chars

            summary_file = country_dir / "country_summary.md"
            summary_file.write_text(summary, encoding="utf-8")
            click.echo(f"  ✅ Wrote country summary → {summary_file}")

if __name__ == "__main__":
    main()

