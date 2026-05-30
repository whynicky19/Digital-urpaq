from fastapi import APIRouter
from app.api.v1.endpoints import auth, users, circles, applications, content, news

api_router = APIRouter()
api_router.include_router(auth.router)
api_router.include_router(users.router)
api_router.include_router(circles.router)
api_router.include_router(applications.router)
api_router.include_router(content.router)
api_router.include_router(news.router)
