from fastapi import APIRouter

from app.api.v1 import auth as app_auth
from app.api.v1 import content as app_content
from app.api.v1 import detection as app_detection
from app.api.v1 import chat, guardian, health, learn, user
from app.api.v1.admin import admins, ai, alerts, auth, content, dashboard, risk, risk_rules, settings, stats, user_tags, users

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(app_auth.router)
api_router.include_router(user.router)
api_router.include_router(app_content.router)
api_router.include_router(learn.router)
api_router.include_router(app_detection.router)
api_router.include_router(guardian.router)
api_router.include_router(chat.router)
api_router.include_router(auth.router)
api_router.include_router(dashboard.router)
api_router.include_router(user_tags.router)
api_router.include_router(users.router)
api_router.include_router(content.router)
api_router.include_router(risk.router)
api_router.include_router(ai.router)
api_router.include_router(stats.router)
api_router.include_router(admins.router)
api_router.include_router(settings.router)
api_router.include_router(risk_rules.router)
api_router.include_router(alerts.router)
