"""
AI summarizer using Groq (llama-3.3-70b-versatile).
Generates a structured daily digest from a list of articles.
"""
import json
import os
import re
from typing import List

from groq import Groq

from .searcher import Article

GROQ_MODEL = "llama-3.3-70b-versatile"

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


def _parse_response(raw: str) -> dict:
    """
    Parse the JSON response, stripping any markdown code fences
    the model might wrap around the JSON.
    """
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.MULTILINE)
    return json.loads(cleaned)


def summarize_articles(articles: List[Article]) -> dict:
    """
    Use Groq to generate a structured digest from the given articles.

    Args:
        articles: List of Article objects to summarize.

    Returns:
        A dict with keys "overall_summary" and "articles".
    """
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is not set. "
            "Get a free key at https://console.groq.com"
        )

    client = Groq(api_key=api_key)
    articles_text = _format_articles_for_prompt(articles)
    prompt = DIGEST_PROMPT + articles_text

    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[{"role": "user", "content": prompt}],
    )

    return _parse_response(response.choices[0].message.content)
