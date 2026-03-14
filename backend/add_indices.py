"""Add database indices for performance optimization"""
from app.core.database import SessionLocal, engine
from sqlalchemy import text

db = SessionLocal()

try:
    print("Adding database indices for performance...")
    
    # Articles indices
    indices = [
        "CREATE INDEX IF NOT EXISTS idx_articles_published_at ON articles(published_at DESC)",
        "CREATE INDEX IF NOT EXISTS idx_articles_active ON articles(is_active)",
        "CREATE INDEX IF NOT EXISTS idx_articles_region_language ON articles(region_id, language_id)",
        "CREATE INDEX IF NOT EXISTS idx_articles_source ON articles(source_name)",
        
        # User interactions indices
        "CREATE INDEX IF NOT EXISTS idx_user_interactions_user ON user_interactions(user_id)",
        "CREATE INDEX IF NOT EXISTS idx_user_interactions_article ON user_interactions(article_id)",
        "CREATE INDEX IF NOT EXISTS idx_user_interactions_user_article ON user_interactions(user_id, article_id)",
        "CREATE INDEX IF NOT EXISTS idx_user_interactions_type ON user_interactions(interaction_type)",
        "CREATE INDEX IF NOT EXISTS idx_user_interactions_created ON user_interactions(created_at DESC)",
        
        # Article categories indices
        "CREATE INDEX IF NOT EXISTS idx_article_categories_article ON article_categories(article_id)",
        "CREATE INDEX IF NOT EXISTS idx_article_categories_category ON article_categories(category_id)",
        
        # User preferences indices
        "CREATE INDEX IF NOT EXISTS idx_user_preferences_user ON user_preferences(user_id)",
        
        # Excluded articles indices
        "CREATE INDEX IF NOT EXISTS idx_excluded_articles_user ON excluded_articles(user_id)",
        "CREATE INDEX IF NOT EXISTS idx_excluded_articles_expires ON excluded_articles(expires_at)",
    ]
    
    for idx_sql in indices:
        try:
            db.execute(text(idx_sql))
            print(f"✓ {idx_sql.split('idx_')[1].split(' ON')[0]}")
        except Exception as e:
            print(f"✗ Error creating index: {e}")
    
    db.commit()
    print("\n✅ All indices created successfully!")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
    db.rollback()
finally:
    db.close()
