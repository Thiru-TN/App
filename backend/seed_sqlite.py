"""SQLite-compatible seed script"""
from app.core.database import SessionLocal, Base, engine
from app.models.region import Region
from app.models.language import Language
from app.models.category import Category
from app.models.user import User
from app.models.user_preference import UserPreference
from app.models.user_category_preference import UserCategoryPreference
from app.core.security import get_password_hash

# Create tables
Base.metadata.create_all(bind=engine)

db = SessionLocal()

try:
    # Regions
    regions_data = [
        {"name": "United States", "code": "US"},
        {"name": "United Kingdom", "code": "UK"},
        {"name": "India", "code": "IN"},
        {"name": "Canada", "code": "CA"},
        {"name": "Australia", "code": "AU"},
        {"name": "Germany", "code": "DE"},
        {"name": "France", "code": "FR"},
        {"name": "Japan", "code": "JP"},
        {"name": "Brazil", "code": "BR"},
        {"name": "Mexico", "code": "MX"},
        {"name": "Spain", "code": "ES"},
        {"name": "Italy", "code": "IT"},
        {"name": "China", "code": "CN"},
        {"name": "South Korea", "code": "KR"},
        {"name": "Singapore", "code": "SG"},
    ]
    
    for r in regions_data:
        if not db.query(Region).filter(Region.code == r["code"]).first():
            db.add(Region(**r))
            print(f"✓ Created region: {r['name']}")
    
    # Languages
    languages_data = [
        {"name": "English", "code": "en"},
        {"name": "Hindi", "code": "hi"},
        {"name": "Spanish", "code": "es"},
        {"name": "French", "code": "fr"},
        {"name": "German", "code": "de"},
        {"name": "Japanese", "code": "ja"},
        {"name": "Chinese", "code": "zh"},
        {"name": "Portuguese", "code": "pt"},
        {"name": "Arabic", "code": "ar"},
        {"name": "Russian", "code": "ru"},
        {"name": "Korean", "code": "ko"},
        {"name": "Italian", "code": "it"},
    ]
    
    for l in languages_data:
        if not db.query(Language).filter(Language.code == l["code"]).first():
            db.add(Language(**l))
            print(f"✓ Created language: {l['name']}")
    
    # Categories
    categories_data = [
        {"id": 1, "name": "World", "icon_name": "public"},
        {"id": 2, "name": "Business", "icon_name": "business"},
        {"id": 3, "name": "Technology", "icon_name": "computer"},
        {"id": 4, "name": "Sports", "icon_name": "sports_soccer"},
        {"id": 5, "name": "Health", "icon_name": "health_and_safety"},
        {"id": 6, "name": "Science", "icon_name": "science"},
        {"id": 7, "name": "AI", "icon_name": "psychology"},
        {"id": 8, "name": "India News", "icon_name": "flag"},
        {"id": 9, "name": "Entertainment", "icon_name": "movie"},
        {"id": 10, "name": "Politics", "icon_name": "account_balance"},
        {"id": 11, "name": "Environment", "icon_name": "eco"},
        {"id": 12, "name": "Education", "icon_name": "school"},
        {"id": 13, "name": "Travel", "icon_name": "flight"},
        {"id": 14, "name": "Food", "icon_name": "restaurant"},
        {"id": 15, "name": "Lifestyle", "icon_name": "spa"},
    ]
    
    for c in categories_data:
        if not db.query(Category).filter(Category.id == c["id"]).first():
            db.add(Category(**c))
            print(f"✓ Created category: {c['name']}")
    
    db.commit()
    
    # Test user
    username = "testuser"
    if not db.query(User).filter(User.username == username).first():
        user = User(
            username=username,
            password_hash=get_password_hash("password123"),
            is_active=True
        )
        db.add(user)
        db.flush()
        
        # Preferences
        pref = UserPreference(
            user_id=user.id,
            region_id=1,
            language_id=1,
            theme_mode="light",
            accent_color="blue"
        )
        db.add(pref)
        
        # Category preferences
        for cat_id in [1, 3, 4]:
            db.add(UserCategoryPreference(
                user_id=user.id,
                category_id=cat_id,
                weight=1.0
            ))
        
        db.commit()
        print(f"\n✓ Created test user: {username}")
        print(f"  Password: password123")
    
    print("\n🎉 Database seeded successfully!")
    print("\n📝 You can now:")
    print("  1. Start the server: uvicorn app.main:app --reload")
    print("  2. Open http://localhost:8000/docs")
    print("  3. Login with username: testuser, password: password123")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    import traceback
    traceback.print_exc()
    db.rollback()
finally:
    db.close()
