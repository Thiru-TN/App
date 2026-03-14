"""
Create database tables and admin user
"""
import sys
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings
from app.core.database import Base
from app.core.security import get_password_hash
from app.models.user import User
from app.models.user_preference import UserPreference
from app.models.user_category_preference import UserCategoryPreference
from app.models.region import Region
from app.models.language import Language
from app.models.category import Category
import uuid

# Import all models to ensure they're registered
from app.models import *

def create_tables():
    """Create all database tables"""
    engine = create_engine(settings.DATABASE_URL)
    Base.metadata.create_all(bind=engine)
    print("✅ All tables created successfully!")
    return engine

def create_admin_user(engine):
    """Create admin user with predefined credentials"""
    SessionLocal = sessionmaker(bind=engine)
    db = SessionLocal()
    
    try:
        # Check if admin user already exists
        existing_user = db.query(User).filter(User.username == "Admin").first()
        if existing_user:
            print("⚠️  Admin user already exists!")
            return
        
        # Get region (India = 3)
        india = db.query(Region).filter(Region.name == "India").first()
        if not india:
            print("❌ India region not found! Run seed_sqlite.py first.")
            return
        
        # Get language (English = 1)
        english = db.query(Language).filter(Language.name == "English").first()
        if not english:
            print("❌ English language not found! Run seed_sqlite.py first.")
            return
        
        # Get categories (Sports and Technology)
        sports = db.query(Category).filter(Category.name == "Sports").first()
        technology = db.query(Category).filter(Category.name == "Technology").first()
        
        if not sports or not technology:
            print("❌ Sports or Technology category not found! Run seed_sqlite.py first.")
            return
        
        # Create admin user
        admin_user = User(
            id=uuid.uuid4(),
            username="Admin",
            password_hash=get_password_hash("Password123"),
            is_active=True
        )
        db.add(admin_user)
        db.flush()
        
        # Create user preferences
        user_pref = UserPreference(
            user_id=admin_user.id,
            region_id=india.id,
            language_id=english.id,
            theme_mode='light',
            accent_color='blue'
        )
        db.add(user_pref)
        
        # Create category preferences
        sports_pref = UserCategoryPreference(
            user_id=admin_user.id,
            category_id=sports.id,
            weight=1.0
        )
        db.add(sports_pref)
        
        tech_pref = UserCategoryPreference(
            user_id=admin_user.id,
            category_id=technology.id,
            weight=1.0
        )
        db.add(tech_pref)
        
        # Commit all changes
        db.commit()
        
        print("✅ Admin user created successfully!")
        print(f"   Username: Admin")
        print(f"   Password: Password123")
        print(f"   Region: India")
        print(f"   Language: English")
        print(f"   Interests: Sports, Technology")
        
    except Exception as e:
        db.rollback()
        print(f"❌ Error creating admin user: {e}")
        import traceback
        traceback.print_exc()
    finally:
        db.close()

if __name__ == "__main__":
    print("Creating database tables and admin user...")
    print("=" * 50)
    
    # Create tables
    engine = create_tables()
    
    # Create admin user
    create_admin_user(engine)
    
    print("=" * 50)
    print("Done!")
