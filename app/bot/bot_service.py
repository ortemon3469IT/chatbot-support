import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass
from datetime import datetime

from app.bot.language import Language, detect_language, normalize_text
from app.bot.phrases import (
    DATE_TEMPLATE,
    FALLBACK_INTRO,
    HELP_INTRO,
    MONTHS,
    TIME_TEMPLATE,
    WEEKDAYS,
)
from app.bot.topic import CATEGORY_TITLES, DATE_KEY, DYNAMIC_KEYS, HELP_KEY, TIME_KEY, Category, Topic

TIME_FORMAT = "%H:%M"
CONDITION_BONUS = 1
Score = tuple[int, int]


@dataclass(frozen=True)
class _IndexedTopic:
    topic: Topic
    keywords: tuple[str, ...]
    required_any: tuple[str, ...]


def _pad(normalized_text: str) -> str:
    return f" {normalized_text} "


def _normalize_all(phrases: Sequence[str]) -> tuple[str, ...]:
    normalized = (normalize_text(phrase) for phrase in phrases)
    return tuple(phrase for phrase in normalized if phrase)


def _contains(padded_text: str, phrase: str) -> bool:
    return _pad(phrase) in padded_text


class BotService:
    def __init__(
        self,
        topics: Sequence[Topic],
        clock: Callable[[], datetime] = datetime.now,
        rng: random.Random | None = None,
    ) -> None:
        self._validate(topics)
        self._clock = clock
        self._rng = rng or random.Random()
        self._topics = [
            _IndexedTopic(
                topic=topic,
                keywords=_normalize_all(topic.keywords),
                required_any=_normalize_all(topic.required_any),
            )
            for topic in topics
        ]
        self._dynamic_answers: dict[str, Callable[[Language], str]] = {
            HELP_KEY: self._build_help,
            TIME_KEY: self._build_time,
            DATE_KEY: self._build_date,
        }

    def reply(self, text: str) -> str:
        language = detect_language(text)
        padded_text = _pad(normalize_text(text))
        matched_topics = self._find_topics(padded_text)
        if not matched_topics:
            return self._build_fallback(language)
        return "\n\n".join(self._answer_for(topic, language) for topic in matched_topics)

    def _find_topics(self, padded_text: str) -> list[Topic]:
        scored: list[tuple[Score, Topic]] = []
        for indexed in self._topics:
            score = self._score(indexed, padded_text)
            if score is not None:
                scored.append((score, indexed.topic))
        if not scored:
            return []

        best_score, best_topic = scored[0]
        for score, topic in scored[1:]:
            if score > best_score:
                best_score, best_topic = score, topic

        if best_topic.group is None:
            return [best_topic]
        return [
            topic
            for score, topic in scored
            if score == best_score and topic.group == best_topic.group
        ]

    @staticmethod
    def _score(indexed: _IndexedTopic, padded_text: str) -> Score | None:
        if indexed.required_any and not any(_contains(padded_text, phrase) for phrase in indexed.required_any):
            return None
        matched = [phrase for phrase in indexed.keywords if _contains(padded_text, phrase)]
        if not matched:
            return None
        longest = max(matched, key=lambda phrase: (len(phrase.split()), len(phrase)))
        bonus = CONDITION_BONUS if indexed.required_any else 0
        return len(longest.split()) + bonus, len(longest)

    def _answer_for(self, topic: Topic, language: Language) -> str:
        dynamic_answer = self._dynamic_answers.get(topic.key)
        if dynamic_answer is not None:
            return dynamic_answer(language)
        return self._rng.choice(topic.answers[language])

    def _build_topic_list(self, language: Language) -> str:
        lines = []
        for category in Category:
            titles = [
                indexed.topic.titles[language]
                for indexed in self._topics
                if indexed.topic.category is category
            ]
            if titles:
                lines.append(f"• {CATEGORY_TITLES[category][language]}: {', '.join(titles)}")
        return "\n".join(lines)

    def _build_help(self, language: Language) -> str:
        return f"{HELP_INTRO[language]}\n{self._build_topic_list(language)}"

    def _build_fallback(self, language: Language) -> str:
        return f"{FALLBACK_INTRO[language]}\n{self._build_topic_list(language)}"

    def _build_time(self, language: Language) -> str:
        return TIME_TEMPLATE[language].format(time=self._clock().strftime(TIME_FORMAT))

    def _build_date(self, language: Language) -> str:
        now = self._clock()
        return DATE_TEMPLATE[language].format(
            weekday=WEEKDAYS[language][now.weekday()],
            day=now.day,
            month=MONTHS[language][now.month - 1],
            year=now.year,
        )

    @staticmethod
    def _validate(topics: Sequence[Topic]) -> None:
        keys = [topic.key for topic in topics]
        if len(keys) != len(set(keys)):
            raise ValueError("Topic keys must be unique")
        for topic in topics:
            if not topic.keywords:
                raise ValueError(f"Topic '{topic.key}' has no keywords")
            for language in Language:
                if language not in topic.titles:
                    raise ValueError(f"Topic '{topic.key}' has no title for '{language}'")
                if topic.key not in DYNAMIC_KEYS and not topic.answers.get(language):
                    raise ValueError(f"Topic '{topic.key}' has no answers for '{language}'")
