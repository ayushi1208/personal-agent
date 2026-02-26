"""
RSS Feed searcher for AI news articles.
Fetches articles from multiple curated AI/ML news sources.
"""
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import List

import feedparser

RSS_FEEDS = [
    ("Google News - AI Model Release", "https://news.google.com/rss/search?q=AI+model+release+benchmark&hl=en-US&gl=US&ceid=US:en"),
    ("Google News - ML Breakthrough", "https://news.google.com/rss/search?q=machine+learning+breakthrough+research&hl=en-US&gl=US&ceid=US:en"),
    ("ArXiv cs.AI", "http://rss.arxiv.org/rss/cs.AI"),
    ("ArXiv cs.LG", "http://rss.arxiv.org/rss/cs.LG"),
    ("ArXiv cs.CL", "http://rss.arxiv.org/rss/cs.CL"),
    ("Hugging Face Blog", "https://huggingface.co/blog/feed.xml"),
    ("DeepMind Blog", "https://deepmind.google/discover/blog/rss.xml"),
    ("MIT Technology Review - AI", "https://www.technologyreview.com/feed/"),
    ("TechCrunch - AI", "https://techcrunch.com/category/artificial-intelligence/feed/"),
    ("VentureBeat - AI", "https://venturebeat.com/category/ai/feed/"),
]


@dataclass
class Article:
    title: str
    url: str
    source: str
    description: str
    published: datetime


def _strip_html(text: str) -> str:
    """Remove HTML tags from text."""
    return re.sub(r"<[^>]+>", "", text).strip()


def _parse_published(entry) -> datetime:
    """Parse publication date from a feed entry, falling back to now."""
    if hasattr(entry, "published_parsed") and entry.published_parsed:
        try:
            return datetime(*entry.published_parsed[:6], tzinfo=timezone.utc)
        except Exception:
            pass
    return datetime.now(timezone.utc)


def fetch_articles(hours: int = 24, max_articles: int = 20) -> List[Article]:
    """
    Fetch AI news articles from RSS feeds published within the last `hours` hours.

    Args:
        hours: How far back to look for articles (default: 24 hours).
        max_articles: Maximum number of articles to return (default: 20).

    Returns:
        List of Article objects sorted by recency.
    """
    cutoff = datetime.now(timezone.utc) - timedelta(hours=hours)
    articles: List[Article] = []
    seen_urls: set = set()

    for source_name, feed_url in RSS_FEEDS:
        try:
            feed = feedparser.parse(feed_url)
            for entry in feed.entries:
                pub_date = _parse_published(entry)

                # Skip articles older than the cutoff
                if pub_date < cutoff:
                    continue

                article_url = entry.get("link", "")
                if not article_url or article_url in seen_urls:
                    continue
                seen_urls.add(article_url)

                raw_description = (
                    entry.get("summary", "")
                    or entry.get("description", "")
                    or ""
                )
                description = _strip_html(raw_description)[:600]

                articles.append(
                    Article(
                        title=entry.get("title", "No title"),
                        url=article_url,
                        source=source_name,
                        description=description,
                        published=pub_date,
                    )
                )
        except Exception as e:
            print(f"Warning: Failed to fetch feed '{source_name}': {e}")

    # Sort by most recent and cap the list
    articles.sort(key=lambda a: a.published, reverse=True)
    return articles[:max_articles]
