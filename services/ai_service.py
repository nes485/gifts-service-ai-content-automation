"""
AI Content Generation Service
------------------------------
Takes the raw text of a content-request email and uses an LLM (Google Gemini)
to generate structured marketing content: a blog post, a LinkedIn post,
and a short product description.

Uses Gemini Structured Outputs (response_mime_type="application/json" +
response_json_schema) so the response always matches a predictable shape
that the rest of the pipeline can rely on without fragile string parsing.
"""

import json
import logging
import os
from typing import Dict

from google import genai
from google.genai import errors as genai_errors
from google.genai import types

logger = logging.getLogger(__name__)

CONTENT_JSON_SCHEMA = {
    "type": "object",
    "properties": {
        "blog_title": {"type": "string"},
        "blog_content": {"type": "string"},
        "linkedin_post": {"type": "string"},
        "product_description": {"type": "string"},
    },
    "required": [
        "blog_title",
        "blog_content",
        "linkedin_post",
        "product_description",
    ],
    "additionalProperties": False,
}

SYSTEM_PROMPT = (
    "You are a marketing content writer for 'Gifts Service', a company that "
    "sells customized corporate gift boxes. Given a content request email, "
    "generate: 1) a blog post (title + body, 150-300 words), 2) a LinkedIn "
    "post (under 150 words, professional and engaging, with relevant "
    "hashtags), 3) a short product description (2-3 sentences). If the "
    "email does not explicitly ask for one of these formats, still fill "
    "that field with a short, relevant piece of content instead of leaving "
    "it empty. Always respond ONLY with the requested JSON structure."
)


class AIServiceError(Exception):
    """Raised when content generation fails."""


def generate_content(email_body: str) -> Dict[str, str]:
    """
    Generate structured marketing content from an email body using an LLM.

    Args:
        email_body: The raw text of the customer/content-request email.

    Returns:
        A dictionary with keys: blog_title, blog_content, linkedin_post,
        product_description.

    Raises:
        AIServiceError: If the API call fails or returns an unparsable
            response.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    if not api_key:
        raise AIServiceError("GEMINI_API_KEY is not set. Check your .env file.")

    client = genai.Client(api_key=api_key)

    try:
        response = client.models.generate_content(
            model=model,
            contents=email_body,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_PROMPT,
                temperature=0.7,
                response_mime_type="application/json",
                response_json_schema=CONTENT_JSON_SCHEMA,
            ),
        )
        raw_content = response.text
        if not raw_content:
            raise AIServiceError("Gemini returned an empty response.")

        return json.loads(raw_content)

    except genai_errors.APIError as exc:
        logger.error("Gemini API error: %s", exc)
        raise AIServiceError(f"Failed to generate content: {exc}") from exc
    except (json.JSONDecodeError, KeyError, TypeError) as exc:
        logger.error("Could not parse AI response: %s", exc)
        raise AIServiceError(f"Invalid response format from AI service: {exc}") from exc
