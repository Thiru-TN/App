"""
Fetch real news articles from RSS feeds (synchronous version)
"""
import feedparser
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.models.article import Article
from app.models.category import Category
from app.models.region import Region
from app.models.language import Language
from app.models.article_category import ArticleCategory
from datetime import datetime
import uuid
import time

# RSS Feeds to fetch from
RSS_FEEDS = [
    # International - CNN
    {
        "url": "http://rss.cnn.com/rss/edition_world.rss",
        "source_name": "CNN World",
        "category": "World"
    },
    {
        "url": "http://rss.cnn.com/rss/edition_technology.rss",
        "source_name": "CNN Tech",
        "category": "Technology"
    },
    # International - BBC
    {
        "url": "https://feeds.bbci.co.uk/news/world/rss.xml",
        "source_name": "BBC World",
        "category": "World"
    },
    {
        "url": "https://feeds.bbci.co.uk/news/business/rss.xml",
        "source_name": "BBC Business",
        "category": "Business"
    },
    {
        "url": "https://feeds.bbci.co.uk/sport/rss.xml",
        "source_name": "BBC Sport",
        "category": "Sports"
    },
    {
        "url": "https://feeds.bbci.co.uk/news/technology/rss.xml",
        "source_name": "BBC Technology",
        "category": "Technology"
    },
    # India - Times of India
    {
        "url": "https://timesofindia.indiatimes.com/rssfeedstopstories.cms",
        "source_name": "Times of India",
        "category": "World"
    },
    {
        "url": "https://timesofindia.indiatimes.com/rssfeeds/1898055.cms",
        "source_name": "TOI Business",
        "category": "Business"
    },
    {
        "url": "https://timesofindia.indiatimes.com/rssfeeds/5880659.cms",
        "source_name": "TOI Tech",
        "category": "Technology"
    },
    {
        "url": "https://timesofindia.indiatimes.com/rssfeeds/4719148.cms",
        "source_name": "TOI Sports",
        "category": "Sports"
    },
    # India - The Hindu
    {
        "url": "https://www.thehindu.com/news/national/feeder/default.rss",
        "source_name": "The Hindu",
        "category": "World"
    },
    {
        "url": "https://www.thehindu.com/business/feeder/default.rss",
        "source_name": "Hindu Business",
        "category": "Business"
    },
    {
        "url": "https://www.thehindu.com/sci-tech/technology/feeder/default.rss",
        "source_name": "Hindu Tech",
        "category": "Technology"
    },
    {
        "url": "https://www.thehindu.com/sport/feeder/default.rss",
        "source_name": "Hindu Sport",
        "category": "Sports"
    },
    # India - NDTV
    {
        "url": "https://feeds.feedburner.com/ndtvnews-top-stories",
        "source_name": "NDTV News",
        "category": "World"
    },
    {
        "url": "https://feeds.feedburner.com/ndtvprofit-latest",
        "source_name": "NDTV Business",
        "category": "Business"
    },
    {
        "url": "https://feeds.feedburner.com/ndtvsports-latest",
        "source_name": "NDTV Sports",
        "category": "Sports"
    },
]

def fetch_real_news():
    """Fetch real news articles from RSS feeds"""
    engine = create_engine(settings.DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Get categories
        categories = {cat.name: cat for cat in db.query(Category).all()}
        if not categories:
            print("❌ No categories found! Run seed_sqlite.py first.")
            return
        
        # Get default region and language
        region = db.query(Region).filter(Region.name == "United States").first()
        language = db.query(Language).filter(Language.name == "English").first()
        
        if not region or not language:
            print("❌ No region or language found!")
            return
        
        total_added = 0
        total_skipped = 0
        
        print("\n🔄 Fetching real news articles from RSS feeds...")
        print("=" * 60)
        
        for feed_config in RSS_FEEDS:
            print(f"\n📡 Fetching from {feed_config['source_name']}...")
            
            try:
                # Parse RSS feed
                feed = feedparser.parse(feed_config['url'])
                
                if not feed.entries:
                    print(f"   ⚠️  No entries found")
                    continue
                
                category_name = feed_config['category']
                category = categories.get(category_name)
                
                if not category:
                    print(f"   ⚠️  Category '{category_name}' not found, skipping")
                    continue
                
                # Process each entry
                for entry in feed.entries[:5]:  # Limit to 5 articles per feed
                    try:
                        # Extract article data
                        title = entry.get('title', 'No title')
                        url = entry.get('link', '')
                        summary = entry.get('summary', entry.get('description', ''))
                        
                        # Clean summary (remove HTML tags)
                        if summary:
                            import re
                            summary = re.sub('<[^<]+?>', '', summary)
                            summary = summary[:500]  # Limit length
                        
                        # Parse published date
                        published_at = datetime.now()
                        if hasattr(entry, 'published_parsed') and entry.published_parsed:
                            published_at = datetime(*entry.published_parsed[:6])
                        
                        # Check if article already exists
                        existing = db.query(Article).filter(Article.url == url).first()
                        if existing:
                            total_skipped += 1
                            continue
                        
                        # Create article
                        article = Article(
                            id=uuid.uuid4(),
                            title=title,
                            summary=summary,
                            url=url,
                            source_name=feed_config['source_name'],
                            region_id=region.id,
                            language_id=language.id,
                            published_at=published_at,
                            is_active=True
                        )
                        db.add(article)
                        db.flush()
                        
                        # Add category association
                        article_category = ArticleCategory(
                            article_id=article.id,
                            category_id=category.id
                        )
                        db.add(article_category)
                        
                        total_added += 1
                        print(f"   ✅ Added: {title[:60]}...")
                        
                    except Exception as e:
                        print(f"   ❌ Error processing entry: {e}")
                        continue
                
                # Small delay between feeds
                time.sleep(1)
                
            except Exception as e:
                print(f"   ❌ Error fetching feed: {e}")
                continue
        
        # Commit all changes
        db.commit()
        
        print("\n" + "=" * 60)
        print(f"✅ Successfully added {total_added} real news articles!")
        print(f"⏭️  Skipped {total_skipped} duplicate articles")
        
        # Show articles by category
        print("\n📊 Articles by category:")
        for cat_name, cat in categories.items():
            count = db.query(ArticleCategory).filter(
                ArticleCategory.category_id == cat.id
            ).count()
            if count > 0:
                print(f"   - {cat_name}: {count} articles")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error fetching news: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    print("🌐 Fetching Real News Articles from RSS Feeds")
    print("=" * 60)
    fetch_real_news()
    print("\n✅ Done! Refresh your app to see real news articles.")
