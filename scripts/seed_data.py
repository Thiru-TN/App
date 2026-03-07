#!/usr/bin/env python3
"""
Seed script to populate database with initial data
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.core.database import SessionLocal
from backend.app.models.region import Region
from backend.app.models.language import Language
from backend.app.models.category import Category
from backend.app.models.user import User
from backend.app.models.user_preference import UserPreference
from backend.app.models.user_category_preference import UserCategoryPreference
from backend.app.models.user_embedding import UserEmbedding
from backend.app.core.security import get_password_hash


def seed_regions(db):
    """Create default regions"""
    regions = [
        {"name": "United States", "code": "US"},
        {"name": "United Kingdom", "code": "UK"},
        {"name": "India", "code": "IN"},
        {"name": "Canada", "code": "CA"},
        {"name": "Australia", "code": "AU"},
    ]
    
    for region_data in regions:
        existing = db.query(Region).filter(Region.code == region_data["code"]).first()
        if not existing:
            region = Region(**region_data)
            db.add(region)
            print(f"Created region: {region_data['name']}")
    
    db.commit()


def seed_languages(db):
    """Create default languages"""
    languages = [
        {"name": "English", "code": "en"},
        {"name": "Hindi", "code": "hi"},
        {"name": "Spanish", "code": "es"},
        {"name": "French", "code": "fr"},
    ]
    
    for lang_data in languages:
        existing = db.query(Language).filter(Language.code == lang_data["code"]).first()
        if not existing:
            language = Language(**lang_data)
            db.add(language)
            print(f"Created language: {lang_data['name']}")
    
    db.commit()


def seed_categories(db):
    """Create default categories"""
    categories = [
        {"id": 1, "name": "World", "icon_name": "public"},
        {"id": 2, "name": "Business", "icon_name": "business"},
        {"id": 3, "name": "Technology", "icon_name": "computer"},
        {"id": 4, "name": "Sports", "icon_name": "sports_soccer"},
        {"id": 5, "name": "Health", "icon_name": "health_and_safety"},
        {"id": 6, "name": "Science", "icon_name": "science"},
        {"id": 7, "name": "AI", "icon_name": "psychology"},
        {"id": 8, "name": "India News", "icon_name": "flag"},
    ]
    
    for cat_data in categories:
        existing = db.query(Category).filter(Category.id == cat_data["id"]).first()
        if not existing:
            category = Category(**cat_data)
            db.add(category)
            print(f"Created category: {cat_data['name']}")
    
    db.commit()


def seed_test_user(db):
    """Create a test user"""
    username = "testuser"
    
    # Check if user exists
    existing = db.query(User).filter(User.username == username).first()
    if existing:
        print(f"Test user '{username}' already exists")
        return
    
    # Get region and language IDs
    us_region = db.query(Region).filter(Region.code == "US").first()
    en_language = db.query(Language).filter(Language.code == "en").first()
    
    if not us_region or not en_language:
        print("Error: Regions and languages must be seeded first")
        return
    
    # Create user
    user = User(
        username=username,
        password_hash=get_password_hash("password123"),
        is_active=True
    )
    db.add(user)
    db.flush()
    
    # Create user preferences
    preferences = UserPreference(
        user_id=user.id,
        region_id=us_region.id,
        language_id=en_language.id,
        theme_mode="light",
        accent_color="blue"
    )
    db.add(preferences)
    
    # Create category preferences
    category_ids = [1, 3, 4]  # World, Technology, Sports
    for cat_id in category_ids:
        cat_pref = UserCategoryPreference(
            user_id=user.id,
            category_id=cat_id,
            weight=1.0
        )
        db.add(cat_pref)
    
    # Create empty user embedding
    embedding = UserEmbedding(
        user_id=user.id,
        embedding_vector=[0.0] * 384,
        model_version="all-MiniLM-L6-v2"
    )
    db.add(embedding)
    
    db.commit()
    print(f"Created test user: {username} (password: password123)")


def main():
    """Main seeding function"""
    print("Starting database seeding...")
    
    db = SessionLocal()
    try:
        seed_regions(db)
        seed_languages(db)
        seed_categories(db)
        seed_test_user(db)
        
        print("\n✓ Database seeding completed successfully!")
        print("\nTest user credentials:")
        print("  Username: testuser")
        print("  Password: password123")
        
    except Exception as e:
        print(f"\n✗ Error during seeding: {str(e)}")
        db.rollback()
        raise
    finally:
        db.close()


if __name__ == "__main__":
    main()
