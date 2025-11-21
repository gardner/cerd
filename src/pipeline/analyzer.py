import hashlib
import json
import logging
import os
from pathlib import Path
from typing import Optional

from google import genai
from pydantic import ValidationError

from .schema import DocumentAnalysis

logger = logging.getLogger(__name__)

CACHE_DIR = Path("data/.cache/analysis")

class Analyzer:
    def __init__(self, api_key: Optional[str] = None, model_name: str = "gemini-2.0-flash-exp"):
        self.api_key = api_key or os.environ.get("GOOGLE_API_KEY")
        if not self.api_key:
            logger.warning("GOOGLE_API_KEY not found. Analysis will fail if not provided.")

        self.client = genai.Client(api_key=self.api_key)
        self.model_name = model_name

        CACHE_DIR.mkdir(parents=True, exist_ok=True)

    def _get_cache_path(self, text: str) -> Path:
        """Generate a cache path based on the hash of the text."""
        text_hash = hashlib.sha256(text.encode("utf-8")).hexdigest()
        return CACHE_DIR / f"{text_hash}.json"

    def analyze(self, text: str) -> Optional[DocumentAnalysis]:
        """
        Analyze the text using the LLM and return structured data.
        Checks cache first.
        """
        if not text or not text.strip():
            return None

        cache_path = self._get_cache_path(text)
        if cache_path.exists():
            try:
                logger.info("Cache hit for text analysis.")
                data = json.loads(cache_path.read_text(encoding="utf-8"))
                return DocumentAnalysis(**data)
            except Exception as e:
                logger.warning(f"Failed to read cache: {e}")

        if not self.api_key:
            logger.error("No API key provided for analysis.")
            return None

        try:
            logger.info("Sending text to LLM for analysis...")

            prompt = """
            You are an expert human rights researcher analyzing civil society submissions to the UN Committee on the Elimination of Racial Discrimination (CERD).

            Analyze the following text and extract structured information about:
            1. Main themes (e.g., Police Brutality, Housing Discrimination)
            2. Affected groups (e.g., Roma, Indigenous Peoples)
            3. Specific harms (e.g., Evictions, Hate Speech)
            4. Specific laws, bills, or events mentioned
            5. Representative quotes
            6. A severity score (1-10)

            Return the result as a JSON object matching the schema.
            """

            response = self.client.models.generate_content(
                model=self.model_name,
                contents=[prompt, text],
                config={
                    'response_mime_type': 'application/json',
                    'response_schema': DocumentAnalysis,
                },
            )

            if not response.parsed:
                 logger.error("LLM failed to return parsed JSON.")
                 return None

            analysis_result = response.parsed

            # Save to cache
            cache_path.write_text(
                json.dumps(analysis_result.model_dump(), indent=2),
                encoding="utf-8"
            )

            return analysis_result

        except Exception as e:
            logger.error(f"Analysis failed: {e}")
            return None
