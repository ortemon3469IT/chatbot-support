import logging
import mimetypes
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.error_handlers import register_error_handlers
from app.api.middleware import register_request_logging
from app.api.routers import auth, chat
from app.bot.bot_service import BotService
from app.bot.knowledge import KNOWLEDGE_BASE
from app.core.config import Settings, get_settings
from app.core.database import Database
from app.core.logging_config import setup_logging
from app.core.security import TokenManager

logger = logging.getLogger(__name__)

STATIC_DIRECTORY = Path(__file__).resolve().parent.parent / "static"
API_TITLE = "Support Chatbot API"
API_VERSION = "1.0.0"
API_DESCRIPTION = (
    "Support chatbot for learning frontend and backend development. "
    "Register, log in, create a chat session and exchange messages with the bot. "
    "Use the Authorize button and paste the access token from /auth/login."
)
OPENAPI_TAGS = [
    {"name": "auth", "description": "Registration and login"},
    {"name": "chat", "description": "Chat sessions, messages and history"},
]


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or get_settings()
    database = Database(settings.database_url)

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        setup_logging(settings.log_level, settings.log_file)
        logger.info("Application started")
        yield
        await database.dispose()
        logger.info("Application stopped")

    app = FastAPI(
        title=API_TITLE,
        version=API_VERSION,
        description=API_DESCRIPTION,
        openapi_tags=OPENAPI_TAGS,
        lifespan=lifespan,
    )
    app.state.settings = settings
    app.state.database = database
    app.state.token_manager = TokenManager(
        settings.secret_key,
        settings.jwt_algorithm,
        settings.access_token_expire_minutes,
    )
    app.state.bot_service = BotService(KNOWLEDGE_BASE)

    if settings.cors_origin_list:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origin_list,
            allow_methods=["*"],
            allow_headers=["*"],
        )
    register_request_logging(app)
    register_error_handlers(app)
    app.include_router(auth.router)
    app.include_router(chat.router)

    mimetypes.add_type("application/javascript", ".js")
    if STATIC_DIRECTORY.is_dir():
        app.mount("/", StaticFiles(directory=STATIC_DIRECTORY, html=True), name="static")
    return app
