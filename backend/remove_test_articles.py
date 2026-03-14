"""
Remove test articles with example.com URLs
"""
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.models.article import Article

def remove_test_articles():
    engine = create_engine(settings.DATABASE_URL)
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Delete test articles (those with example.com URLs)
        deleted = db.query(Article).filter(Article.url.like('%example.com%')).delete()
        db.commit()
        print(f"✅ Removed {deleted} test articles")
        
        # Show remaining articles
        remaining = db.query(Article).count()
        print(f"📊 Remaining articles: {remaining}")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    print("Removing test articles...")
    remove_test_articles()
    print("Done!")
