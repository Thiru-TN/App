import feedparser
import requests
import re
from datetime import datetime
from typing import List, Dict, Optional
from time import struct_time, mktime
from html import unescape


class RSSParser:
    """Parser for RSS feeds"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (compatible; NewsApp/1.0)'
        })
        self.session.timeout = 30
    
    def fetch_feed(self, feed_url: str) -> Optional[List[Dict]]:
        """
        Fetch and parse RSS feed
        
        Args:
            feed_url: URL of the RSS feed
            
        Returns:
            List of feed entries or None if error
        """
        try:
            # Parse feed using feedparser
            feed = feedparser.parse(feed_url)
            
            # Check if feed was successfully parsed
            if feed.bozo and not feed.entries:
                print(f"Error parsing feed {feed_url}: {feed.bozo_exception}")
                return None
            
            return feed.entries
        
        except requests.RequestException as e:
            print(f"Network error fetching feed {feed_url}: {str(e)}")
            return None
        except Exception as e:
            print(f"Unexpected error fetching feed {feed_url}: {str(e)}")
            return None
    
    def parse_entry(self, entry: Dict, feed_config: Dict) -> Optional[Dict]:
        """
        Parse a single feed entry into article data
        
        Args:
            entry: Feed entry dictionary from feedparser
            feed_config: Feed configuration with source info and category mapping
            
        Returns:
            Article dictionary or None if missing required fields
        """
        try:
            # Extract title (required)
            title = entry.get('title', '').strip()
            if not title:
                return None
            
            # Extract URL (required)
            url = entry.get('link', '').strip()
            if not url:
                return None
            
            # Extract summary/description
            summary = entry.get('summary', entry.get('description', '')).strip()
            summary = self.clean_html(summary) if summary else None
            
            # Extract published date
            published_at = self._parse_date(entry)
            
            # Detect category from entry tags or default to first category
            category_ids = self._detect_categories(entry, feed_config)
            
            # Build article data
            article_data = {
                'title': self.clean_html(title),
                'summary': summary,
                'url': url,
                'source_name': feed_config.get('source_name'),
                'region_code': feed_config.get('region_code'),
                'language_code': feed_config.get('language_code'),
                'published_at': published_at,
                'category_ids': category_ids
            }
            
            return article_data
        
        except Exception as e:
            print(f"Error parsing entry: {str(e)}")
            return None
    
    def _parse_date(self, entry: Dict) -> Optional[datetime]:
        """
        Parse publication date from entry
        
        Args:
            entry: Feed entry dictionary
            
        Returns:
            datetime object or None
        """
        # Try published_parsed first
        if hasattr(entry, 'published_parsed') and entry.published_parsed:
            try:
                return datetime.fromtimestamp(mktime(entry.published_parsed))
            except (ValueError, OverflowError):
                pass
        
        # Try updated_parsed
        if hasattr(entry, 'updated_parsed') and entry.updated_parsed:
            try:
                return datetime.fromtimestamp(mktime(entry.updated_parsed))
            except (ValueError, OverflowError):
                pass
        
        # Default to current time if no date found
        return datetime.utcnow()
    
    def _detect_categories(self, entry: Dict, feed_config: Dict) -> List[int]:
        """
        Detect categories from entry tags
        
        Args:
            entry: Feed entry dictionary
            feed_config: Feed configuration with category mapping
            
        Returns:
            List of category IDs
        """
        category_ids = []
        category_mapping = feed_config.get('category_mapping', {})
        
        # Check entry tags
        if hasattr(entry, 'tags') and entry.tags:
            for tag in entry.tags:
                tag_term = tag.get('term', '').lower()
                if tag_term in category_mapping:
                    category_id = category_mapping[tag_term]
                    if category_id not in category_ids:
                        category_ids.append(category_id)
        
        # Check entry categories
        if hasattr(entry, 'category') and entry.category:
            category_term = entry.category.lower()
            if category_term in category_mapping:
                category_id = category_mapping[category_term]
                if category_id not in category_ids:
                    category_ids.append(category_id)
        
        # If no categories detected, use first category from mapping as default
        if not category_ids and category_mapping:
            category_ids.append(list(category_mapping.values())[0])
        
        return category_ids
    
    def is_paywalled(self, url: str) -> bool:
        """
        Check if URL is behind a paywall
        
        Args:
            url: Article URL
            
        Returns:
            True if paywalled, False otherwise
        """
        try:
            response = self.session.head(url, allow_redirects=True, timeout=10)
            
            # Check for common paywall indicators
            paywall_indicators = [
                'paywall',
                'subscription',
                'premium',
                'subscriber-only'
            ]
            
            # Check response headers
            content_type = response.headers.get('Content-Type', '').lower()
            if any(indicator in content_type for indicator in paywall_indicators):
                return True
            
            # Check for paywall in URL
            if any(indicator in url.lower() for indicator in paywall_indicators):
                return True
            
            return False
        
        except requests.RequestException:
            # If we can't check, assume it's not paywalled
            return False
    
    def clean_html(self, text: str) -> str:
        """
        Remove HTML tags and clean text
        
        Args:
            text: Text with HTML tags
            
        Returns:
            Clean text
        """
        if not text:
            return ""
        
        # Unescape HTML entities
        text = unescape(text)
        
        # Remove HTML tags
        text = re.sub(r'<[^>]+>', '', text)
        
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        
        # Strip leading/trailing whitespace
        text = text.strip()
        
        return text
