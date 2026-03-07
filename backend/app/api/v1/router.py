from fastapi import APIRouter
from app.api.v1.endpoints import auth

# Create main API router
api_router = APIRouter()

# Include endpoint routers
api_router.include_router(
    auth.router,
    prefix="/auth",
    tags=["authentication"]
)

# Additional routers will be added here as they are created
# api_router.include_router(articles.router, prefix="/articles", tags=["articles"])
# api_router.include_router(users.router, prefix="/users", tags=["users"])
# api_router.include_router(feed.router, prefix="/feed", tags=["feed"])
