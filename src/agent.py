"""
Main pipeline orchestrator for the AI News Digest agent.
Coordinates fetching, summarizing, and emailing the daily digest.
"""
from __future__ import annotations

from .searcher import fetch_articles
from .summarizer import summarize_articles
from .emailer import send_email


def run_digest(hours: int = 24, max_articles: int = 15) -> None:
    """
    Run the full AI news digest pipeline:
      1. Fetch articles from RSS feeds published in the last `hours` hours.
      2. Summarize them using Google Gemini.
      3. Send the digest via email.

    Args:
        hours: How far back to look for articles (default: 24).
        max_articles: Maximum number of articles to summarize (default: 15).
    """
    print("[1/3] Fetching latest AI articles from RSS feeds...")
    articles = fetch_articles(hours=hours, max_articles=max_articles)

    if not articles:
        print("  No new articles found in the last 24 hours. Skipping digest.")
        return

    print(f"  Found {len(articles)} articles.")

    print("[2/3] Summarizing with Google Gemini...")
    digest = summarize_articles(articles)
    print(f"  Digest ready — {len(digest.get('articles', []))} stories included.")

    print("[3/3] Sending email...")
    send_email(digest)

    print("Done! Digest sent successfully.")
