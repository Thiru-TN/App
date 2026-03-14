"""
RSS Feed Configuration

This module contains the list of RSS feeds to be ingested.
Category IDs should match the categories table in the database.
"""

from typing import List, Dict

RSS_FEEDS = [
    # US Sources
    {
        "url": "http://rss.cnn.com/rss/edition.rss",
        "source_name": "CNN",
        "region_code": "US",
        "language_code": "en",
        "category_mapping": {
            "world": 1,
            "business": 2,
            "technology": 3,
            "sports": 4,
            "health": 5,
        }
    },
    {
        "url": "http://rss.cnn.com/rss/edition_world.rss",
        "source_name": "CNN World",
        "region_code": "US",
        "language_code": "en",
        "category_mapping": {"world": 1}
    },
    {
        "url": "http://rss.cnn.com/rss/edition_technology.rss",
        "source_name": "CNN Tech",
        "region_code": "US",
        "language_code": "en",
        "category_mapping": {"technology": 3}
    },
    {
        "url": "https://techcrunch.com/feed/",
        "source_name": "TechCrunch",
        "region_code": "US",
        "language_code": "en",
        "category_mapping": {
            "startups": 3,
            "tech": 3,
            "ai": 7,
            "security": 3,
            "apps": 3,
        }
    },
    
    # UK Sources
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
            "science": 6,
            "health": 5,
        }
    },
    {
        "url": "https://feeds.bbci.co.uk/news/world/rss.xml",
        "source_name": "BBC World",
        "region_code": "UK",
        "language_code": "en",
        "category_mapping": {"world": 1}
    },
    {
        "url": "https://feeds.bbci.co.uk/news/business/rss.xml",
        "source_name": "BBC Business",
        "region_code": "UK",
        "language_code": "en",
        "category_mapping": {"business": 2}
    },
    {
        "url": "https://feeds.bbci.co.uk/news/technology/rss.xml",
        "source_name": "BBC Technology",
        "region_code": "UK",
        "language_code": "en",
        "category_mapping": {"technology": 3}
    },
    
    # India Sources
    {
        "url": "https://timesofindia.indiatimes.com/rssfeeds/1221656.cms",
        "source_name": "Times of India",
        "region_code": "IN",
        "language_code": "en",
        "category_mapping": {
            "india": 8,
            "world": 1,
            "business": 2,
            "tech": 3,
            "sports": 4,
        }
    },
    {
        "url": "https://timesofindia.indiatimes.com/rssfeeds/-2128936835.cms",
        "source_name": "Times of India - India",
        "region_code": "IN",
        "language_code": "en",
        "category_mapping": {"india": 8}
    },
    {
        "url": "https://timesofindia.indiatimes.com/rssfeeds/1898055.cms",
        "source_name": "Times of India - Business",
        "region_code": "IN",
        "language_code": "en",
        "category_mapping": {"business": 2}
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
    },
    {
        "url": "https://www.thehindu.com/news/national/feeder/default.rss",
        "source_name": "The Hindu - National",
        "region_code": "IN",
        "language_code": "en",
        "category_mapping": {"india": 8}
    },
    {
        "url": "https://feeds.feedburner.com/ndtvnews-top-stories",
        "source_name": "NDTV",
        "region_code": "IN",
        "language_code": "en",
        "category_mapping": {
            "india": 8,
            "world": 1,
            "business": 2,
            "technology": 3,
            "sports": 4,
        }
    },
    {
        "url": "https://feeds.feedburner.com/ndtvnews-india-news",
        "source_name": "NDTV India",
        "region_code": "IN",
        "language_code": "en",
        "category_mapping": {"india": 8}
    },
    {
        "url": "https://feeds.feedburner.com/ndtvprofit-latest",
        "source_name": "NDTV Business",
        "region_code": "IN",
        "language_code": "en",
        "category_mapping": {"business": 2}
    },
    
    # Additional International Sources
    {
        "url": "https://www.aljazeera.com/xml/rss/all.xml",
        "source_name": "Al Jazeera",
        "region_code": "US",
        "language_code": "en",
        "category_mapping": {
            "world": 1,
            "politics": 10,
            "business": 2,
        }
    },
    {
        "url": "https://rss.nytimes.com/services/xml/rss/nyt/World.xml",
        "source_name": "New York Times World",
        "region_code": "US",
        "language_code": "en",
        "category_mapping": {"world": 1}
    },
    {
        "url": "https://rss.nytimes.com/services/xml/rss/nyt/Technology.xml",
        "source_name": "New York Times Tech",
        "region_code": "US",
        "language_code": "en",
        "category_mapping": {"technology": 3}
    },
]


def get_rss_feeds() -> List[Dict]:
    """
    Get the list of RSS feeds to be ingested
    
    Returns:
        List of feed configuration dictionaries
    """
    return RSS_FEEDS
