from app.bot.knowledge.backend import BACKEND
from app.bot.knowledge.frontend import FRONTEND
from app.bot.knowledge.history import HISTORY
from app.bot.knowledge.small_talk import SMALL_TALK
from app.bot.knowledge.tools import TOOLS
from app.bot.topic import Topic

KNOWLEDGE_BASE: tuple[Topic, ...] = (*SMALL_TALK, *HISTORY, *FRONTEND, *BACKEND, *TOOLS)
