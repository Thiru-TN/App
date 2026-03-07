from fastapi import APIRouter
from app.api.v1.endpoints import auth, admin, news

# Create main API router
api_router = APIRouter()

# Include endpoint routers
api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["authentication"]
)

api_router.include_router(
    admin.router,
    prefix="/admin",
    tags=["admin"]
)

api_router.include_router(
    news.router,
    prefix="/news",
    tags=["news"]
)

# Additional routers will be added here as they are created
# api_router.include_router(users.router, prefix="/users", tags=["users"])
# api_router.include_router(interactions.router, prefix="/interactions", tags=["interactions"])
