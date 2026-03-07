from fastapi import APIRouter
from app.api.v1.endpoints import auth, admin, news, interactions, user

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

api_router.include_router(
    interactions.router,
    prefix="/interactions",
    tags=["interactions"]
)

api_router.include_router(
    user.router,
    prefix="/user",
    tags=["user"]
)
