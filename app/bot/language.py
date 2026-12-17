import re
from enum import StrEnum

CYRILLIC_PATTERN = re.compile(r"[а-яё]", re.IGNORECASE)
NON_WORD_PATTERN = re.compile(r"[^а-яa-z0-9]+")


class Language(StrEnum):
    RU = "ru"
    EN = "en"


def detect_language(text: str) -> Language:
    return Language.RU if CYRILLIC_PATTERN.search(text) else Language.EN


def normalize_text(text: str) -> str:
    lowered = text.lower().replace("ё", "е")
    return NON_WORD_PATTERN.sub(" ", lowered).strip()
