"""
RSS Feed Configuration

This module contains the list of RSS feeds to be ingested.
Category IDs should match the categories table in the database.
"""

from typing import List, Dict

RSS_FEEDS = [
    {
        "url": "http://rss.cnn.com/rss/edition.rss",
        "source_name": "CNN",
        "region_code": "US",
        "language_code": "en",
        "category_mapping": {
            "world": 1,      # category_id for World
            "business": 2,   # category_id for Business
            "technology": 3, # category_id for Technology
            "sports": 4,     # category_id for Sports
            "health": 5,     # category_id for Health
        }
    },
    {
        "url": "https://feeds.bbci.co.uk/news/rss.xml",
        "source_name": "BBC",
        "region_code": "UK",
        "language_code": "en",
        "category_mapping": {
            "world": 1,
            "uk": 1,
            "business": 2,
            "technology": 3,
            "science": 6,    # category_id for Science
            "health": 5,
        }
    },
    {
        "url": "https://techcrunch.com/feed/",
        "source_name": "TechCrunch",
        "region_code": "US",
        "language_code": "en",
        "category_mapping": {
            "startups": 3,
            "tech": 3,
            "ai": 7,         # category_id for AI
            "security": 3,
            "apps": 3,
        }
    },
    {
        "url": "https://timesofindia.indiatimes.com/rssfeeds/1221656.cms",
        "source_name": "Times of India",
        "region_code": "IN",
        "language_code": "en",
        "category_mapping": {
            "india": 8,       # category_id for India News
            "world": 1,
            "business": 2,
            "tech": 3,
            "sports": 4,
        }
    },
    {
        "url": "https://www.thehindu.com/news/feeder/default.rss",
        "source_name": "The Hindu",
        "region_code": "IN",
        "language_code": "en",
        "category_mapping": {
            "national": 8,
            "international": 1,
            "business": 2,
            "technology": 3,
            "sport": 4,
        }
    }
]


def get_rss_feeds() -> List[Dict]:
    """
    Get the list of RSS feeds to be ingested
    
    Returns:
        List of feed configuration dictionaries
    """
    return RSS_FEEDS
