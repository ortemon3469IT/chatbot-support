from datetime import datetime

import pytest

from app.bot.bot_service import BotService
from app.bot.knowledge import KNOWLEDGE_BASE
from app.bot.language import Language, detect_language, normalize_text
from app.bot.topic import DYNAMIC_KEYS

FIXED_MOMENT = datetime(2026, 12, 15, 9, 5)


@pytest.fixture
def bot() -> BotService:
    return BotService(KNOWLEDGE_BASE, clock=lambda: FIXED_MOMENT)


def test_detect_language() -> None:
    assert detect_language("привет") is Language.RU
    assert detect_language("hello") is Language.EN
    assert detect_language("привет hello") is Language.RU


def test_normalize_text_removes_punctuation_and_yo() -> None:
    assert normalize_text("  Твоё  ИМЯ?! ") == "твое имя"


@pytest.mark.parametrize(
    ("message", "expected"),
    [
        ("что такое flexbox", "Flexbox"),
        ("what is localStorage", "localStorage"),
        ("как работает fetch", "fetch"),
        ("расскажи про фронтенд", "Фронтенд"),
        ("what is typescript", "TypeScript"),
    ],
)
def test_topic_replies(bot: BotService, message: str, expected: str) -> None:
    assert expected.lower() in bot.reply(message).lower()


def test_greeting_in_both_languages(bot: BotService) -> None:
    greeting = next(topic for topic in KNOWLEDGE_BASE if topic.key == "greeting")

    assert bot.reply("Привет!!!") in greeting.answers[Language.RU]
    assert bot.reply("hello") in greeting.answers[Language.EN]


def test_unknown_text_returns_default_reply_in_user_language(bot: BotService) -> None:
    russian = bot.reply("тытктвтсчт")
    english = bot.reply("asdfgh")

    assert "не понимаю" in russian
    assert "I do not understand" in english
    assert "• Фронтенд:" in russian
    assert "• Frontend:" in english


def test_help_lists_every_category(bot: BotService) -> None:
    reply = bot.reply("помощь")

    for category_title in ("Общение", "История технологий", "Фронтенд", "Бэкенд", "Инструменты"):
        assert category_title in reply


def test_partial_word_does_not_trigger_topic(bot: BotService) -> None:
    assert "не понимаю" in bot.reply("покажи")
    assert "не понимаю" in bot.reply("пожалуйста")


def test_history_for_single_technology(bot: BotService) -> None:
    reply = bot.reply("когда появился js")

    assert "1995" in reply
    assert "CSS1" not in reply


def test_history_for_several_technologies_is_merged(bot: BotService) -> None:
    reply = bot.reply("когда появились js html css typescript")

    for marker in ("1991", "1995", "1996", "2012"):
        assert marker in reply


def test_history_beats_theory_for_the_same_technology(bot: BotService) -> None:
    assert "1995" in bot.reply("история javascript")
    assert "when was css created" not in bot.reply("when was css created").lower()
    assert "1996" in bot.reply("when was css created")


def test_more_specific_topic_wins(bot: BotService) -> None:
    assert "Flexbox" in bot.reply("css flexbox")
    assert "CSS Grid" in bot.reply("css grid")


def test_time_and_date_use_the_clock(bot: BotService) -> None:
    assert "09:05" in bot.reply("который час")
    assert "вторник, 15 декабря 2026" in bot.reply("какое сегодня число")
    assert "Tuesday, December 15, 2026" in bot.reply("what is the date")


def test_knowledge_base_is_consistent() -> None:
    keys = [topic.key for topic in KNOWLEDGE_BASE]
    assert len(keys) == len(set(keys))
    for topic in KNOWLEDGE_BASE:
        assert topic.keywords
        for language in Language:
            assert topic.titles[language]
            if topic.key not in DYNAMIC_KEYS:
                assert all(topic.answers[language])


def test_invalid_knowledge_base_fails_fast() -> None:
    broken = (KNOWLEDGE_BASE[1], KNOWLEDGE_BASE[1])

    with pytest.raises(ValueError):
        BotService(broken)
