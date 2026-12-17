from dataclasses import dataclass, field
from enum import StrEnum

from app.bot.language import Language

Bilingual = dict[Language, str]
Variants = dict[Language, tuple[str, ...]]

HELP_KEY = "help"
TIME_KEY = "time"
DATE_KEY = "date"
DYNAMIC_KEYS = frozenset({HELP_KEY, TIME_KEY, DATE_KEY})


class Category(StrEnum):
    GENERAL = "general"
    HISTORY = "history"
    FRONTEND = "frontend"
    BACKEND = "backend"
    TOOLS = "tools"


CATEGORY_TITLES: dict[Category, Bilingual] = {
    Category.GENERAL: {Language.RU: "Общение", Language.EN: "Chat"},
    Category.HISTORY: {Language.RU: "История технологий", Language.EN: "Technology history"},
    Category.FRONTEND: {Language.RU: "Фронтенд", Language.EN: "Frontend"},
    Category.BACKEND: {Language.RU: "Бэкенд", Language.EN: "Backend"},
    Category.TOOLS: {Language.RU: "Инструменты", Language.EN: "Tools"},
}


@dataclass(frozen=True)
class Topic:
    key: str
    category: Category
    titles: Bilingual
    keywords: tuple[str, ...]
    answers: Variants = field(default_factory=dict)
    required_any: tuple[str, ...] = ()
    group: str | None = None


def bilingual(ru: str, en: str) -> Bilingual:
    return {Language.RU: ru, Language.EN: en}


def answer(ru: str, en: str) -> Variants:
    return {Language.RU: (ru,), Language.EN: (en,)}


def variants(ru: tuple[str, ...], en: tuple[str, ...]) -> Variants:
    return {Language.RU: ru, Language.EN: en}


def block(*lines: str) -> str:
    return "\n".join(lines)
