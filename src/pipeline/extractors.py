import logging
from pathlib import Path
from typing import Optional

import docx
from bs4 import BeautifulSoup
from markdownify import markdownify as md
from pypdf import PdfReader

logger = logging.getLogger(__name__)

def extract_text(file_path: Path) -> Optional[str]:
    """
    Extract text from a file based on its extension.
    Returns the extracted text or None if extraction failed or extension is unsupported.
    """
    if not file_path.exists():
        logger.error(f"File not found: {file_path}")
        return None

    ext = file_path.suffix.lower()

    try:
        if ext == ".pdf":
            return _extract_from_pdf(file_path)
        elif ext in [".docx", ".doc"]:
            # python-docx only supports .docx, .doc support is limited/non-existent without other libs
            # For now we will try to treat .doc as .docx if possible or fail gracefully
            if ext == ".doc":
                 logger.warning(f"Legacy .doc format not fully supported, attempting as .docx: {file_path}")
            return _extract_from_docx(file_path)
        elif ext in [".html", ".htm"]:
            return _extract_from_html(file_path)
        elif ext in [".txt", ".md"]:
            return file_path.read_text(encoding="utf-8", errors="replace")
        else:
            logger.warning(f"Unsupported file extension: {ext} for {file_path}")
            return None
    except Exception as e:
        logger.error(f"Failed to extract text from {file_path}: {e}")
        return None

def _extract_from_pdf(path: Path) -> str:
    reader = PdfReader(path)
    text = []
    for page in reader.pages:
        extracted = page.extract_text()
        if extracted:
            text.append(extracted)
    return "\n\n".join(text)

def _extract_from_docx(path: Path) -> str:
    doc = docx.Document(path)
    return "\n\n".join([para.text for para in doc.paragraphs])

def _extract_from_html(path: Path) -> str:
    content = path.read_text(encoding="utf-8", errors="replace")
    # Convert HTML to Markdown for cleaner text representation
    # This preserves some structure like headers and lists which might be useful for the LLM
    return md(content)
