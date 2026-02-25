"""
AI summarizer using Google Gemini (free tier).
Generates a structured daily digest from a list of articles.
"""
import json
import os
import re
from typing import List

import google.generativeai as genai

from .searcher import Article

GEMINI_MODEL = "gemini-1.5-flash"

DIGEST_PROMPT = """\
You are an expert AI research curator. You have been given today's AI and machine learning news articles.

Create a concise daily digest with:
1. An "overall_summary": 2-3 sentences capturing the major themes and trends across all articles today.
2. An "articles" list: for each article, include a 1-2 sentence "highlight" that explains the key finding or development in plain English.

Respond ONLY with valid JSON matching this exact structure:
{
  "overall_summary": "...",
  "articles": [
    {
      "title": "article title",
      "source": "source name",
      "url": "article URL",
      "highlight": "1-2 sentence summary of what matters"
    }
  ]
}

Here are the articles:

"""


def _configure_gemini() -> None:
    """Configure the Gemini client with the API key from environment."""
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError(
            "GEMINI_API_KEY is not set. "
            "Get a free key at https://aistudio.google.com/app/apikey"
        )
    genai.configure(api_key=api_key)


def _format_articles_for_prompt(articles: List[Article]) -> str:
    """Format articles into a readable block for the prompt."""
    parts = []
    for i, article in enumerate(articles, 1):
        parts.append(
            f"{i}. Title: {article.title}\n"
            f"   Source: {article.source}\n"
            f"   URL: {article.url}\n"
            f"   Description: {article.description or 'N/A'}"
        )
    return "\n\n".join(parts)


def _parse_gemini_response(raw: str) -> dict:
    """
    Parse the JSON response from Gemini, stripping any markdown code fences
    the model might wrap around the JSON.
    """
    # Remove ```json ... ``` or ``` ... ``` wrappers if present
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.MULTILINE)
    return json.loads(cleaned)


def summarize_articles(articles: List[Article]) -> dict:
    """
    Use Gemini to generate a structured digest from the given articles.

    Args:
        articles: List of Article objects to summarize.

    Returns:
        A dict with keys "overall_summary" and "articles".
    """
    _configure_gemini()
    model = genai.GenerativeModel(GEMINI_MODEL)

    articles_text = _format_articles_for_prompt(articles)
    prompt = DIGEST_PROMPT + articles_text

    response = model.generate_content(prompt)
    return _parse_gemini_response(response.text)
