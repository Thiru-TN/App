"""Simple seed script that runs from backend directory"""
from app.core.database import SessionLocal, Base, engine
from app.models.region import Region
from app.models.language import Language
from app.models.category import Category
from app.models.user import User
from app.models.user_preference import UserPreference
from app.models.user_category_preference import UserCategoryPreference
from app.models.user_embedding import UserEmbedding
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
    ]
    
    for r in regions_data:
        if not db.query(Region).filter(Region.code == r["code"]).first():
            db.add(Region(**r))
            print(f"✓ Created region: {r['name']}")
    
    # Languages
    languages_data = [
        {"name": "English", "code": "en"},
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
        for cat_id in [1, 2, 3]:
            db.add(UserCategoryPreference(
                user_id=user.id,
                category_id=cat_id,
                weight=1.0
            ))
        
        # Empty embedding
        db.add(UserEmbedding(
            user_id=user.id,
            embedding_vector=[0.0] * 384,
            model_version="all-MiniLM-L6-v2"
        ))
        
        db.commit()
        print(f"\n✓ Created test user: {username}")
        print(f"  Password: password123")
    
    print("\n🎉 Database seeded successfully!")
    
except Exception as e:
    print(f"\n❌ Error: {e}")
    db.rollback()
finally:
    db.close()
