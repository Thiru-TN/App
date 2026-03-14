"""
Add test articles to the database
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.models.article import Article
from app.models.category import Category
from app.models.region import Region
from app.models.language import Language
from app.models.article_category import ArticleCategory
from datetime import datetime, timedelta
import uuid

def add_test_articles():
    """Add test articles to the database"""
    engine = create_engine(settings.DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Get categories
        categories = db.query(Category).all()
        if not categories:
            print("❌ No categories found! Run seed_sqlite.py first.")
            return
        
        # Get region and language
        region = db.query(Region).first()
        language = db.query(Language).first()
        
        if not region or not language:
            print("❌ No region or language found! Run seed_sqlite.py first.")
            return
        
        # Sample articles
        test_articles = [
            {
                "title": "Breaking: Major Tech Company Announces New AI Product",
                "summary": "A leading technology company has unveiled its latest artificial intelligence product, promising to revolutionize the industry with advanced machine learning capabilities.",
                "url": "https://example.com/tech-ai-announcement",
                "source_name": "Tech News Daily",
                "category": "Technology",
                "published_at": datetime.now() - timedelta(hours=2)
            },
            {
                "title": "Global Markets Rally on Positive Economic Data",
                "summary": "Stock markets around the world surged today following the release of better-than-expected economic indicators, boosting investor confidence.",
                "url": "https://example.com/markets-rally",
                "source_name": "Financial Times",
                "category": "Business",
                "published_at": datetime.now() - timedelta(hours=5)
            },
            {
                "title": "Championship Final: Underdog Team Claims Victory",
                "summary": "In a stunning upset, the underdog team defeated the favorites in a thrilling championship final that went down to the wire.",
                "url": "https://example.com/championship-final",
                "source_name": "Sports Network",
                "category": "Sports",
                "published_at": datetime.now() - timedelta(hours=8)
            },
            {
                "title": "International Summit Addresses Climate Change",
                "summary": "World leaders gathered at an international summit to discuss urgent climate action, with several countries pledging new commitments to reduce emissions.",
                "url": "https://example.com/climate-summit",
                "source_name": "World News",
                "category": "World",
                "published_at": datetime.now() - timedelta(hours=12)
            },
            {
                "title": "New Study Reveals Benefits of Regular Exercise",
                "summary": "Researchers have published findings showing that regular physical activity can significantly improve mental health and cognitive function.",
                "url": "https://example.com/exercise-study",
                "source_name": "Health Journal",
                "category": "World",
                "published_at": datetime.now() - timedelta(days=1)
            },
            {
                "title": "Startup Raises $100M in Series B Funding",
                "summary": "A promising tech startup has secured $100 million in Series B funding, valuing the company at over $1 billion and earning it unicorn status.",
                "url": "https://example.com/startup-funding",
                "source_name": "Business Insider",
                "category": "Business",
                "published_at": datetime.now() - timedelta(days=1, hours=6)
            },
            {
                "title": "Revolutionary Smartphone Features Unveiled",
                "summary": "The latest smartphone model introduces groundbreaking features including advanced camera technology and extended battery life.",
                "url": "https://example.com/smartphone-features",
                "source_name": "Tech Review",
                "category": "Technology",
                "published_at": datetime.now() - timedelta(days=2)
            },
            {
                "title": "Olympic Athlete Breaks World Record",
                "summary": "An Olympic athlete shattered the world record in their event, marking a historic moment in sports history.",
                "url": "https://example.com/world-record",
                "source_name": "Olympic News",
                "category": "Sports",
                "published_at": datetime.now() - timedelta(days=2, hours=12)
            },
        ]
        
        # Create category lookup
        category_map = {cat.name: cat for cat in categories}
        
        articles_added = 0
        for article_data in test_articles:
            # Create article
            article = Article(
                id=uuid.uuid4(),
                title=article_data["title"],
                summary=article_data["summary"],
                url=article_data["url"],
                source_name=article_data["source_name"],
                region_id=region.id,
                language_id=language.id,
                published_at=article_data["published_at"],
                is_active=True
            )
            db.add(article)
            db.flush()
            
            # Add category association
            category_name = article_data["category"]
            if category_name in category_map:
                article_category = ArticleCategory(
                    article_id=article.id,
                    category_id=category_map[category_name].id
                )
                db.add(article_category)
            
            articles_added += 1
        
        db.commit()
        print(f"✅ Successfully added {articles_added} test articles!")
        print("\nArticles by category:")
        for cat_name, cat in category_map.items():
            count = db.query(ArticleCategory).filter(
                ArticleCategory.category_id == cat.id
            ).count()
            print(f"  - {cat_name}: {count} articles")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error adding test articles: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    print("Adding test articles to database...")
    print("=" * 50)
    add_test_articles()
    print("=" * 50)
    print("Done! Refresh your app to see the articles.")
