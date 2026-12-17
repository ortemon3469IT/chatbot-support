from app.bot.language import Language
from app.bot.topic import Bilingual

HELP_INTRO: Bilingual = {
    Language.RU: "Вот что я умею. Напишите любое слово или фразу из списка:",
    Language.EN: "Here is what I can do. Type any word or phrase from the list:",
}

FALLBACK_INTRO: Bilingual = {
    Language.RU: "Я не понимаю, что вы пытаетесь сказать. Попробуйте переформулировать. Я могу ответить на такие темы:",
    Language.EN: "I do not understand what you are trying to say. Please try to rephrase. I can talk about:",
}

TIME_TEMPLATE: Bilingual = {
    Language.RU: "Сейчас {time} по времени сервера.",
    Language.EN: "It is {time} server time.",
}

DATE_TEMPLATE: Bilingual = {
    Language.RU: "Сегодня {weekday}, {day} {month} {year} года.",
    Language.EN: "Today is {weekday}, {month} {day}, {year}.",
}

WEEKDAYS: dict[Language, tuple[str, ...]] = {
    Language.RU: (
        "понедельник",
        "вторник",
        "среда",
        "четверг",
        "пятница",
        "суббота",
        "воскресенье",
    ),
    Language.EN: (
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ),
}

MONTHS: dict[Language, tuple[str, ...]] = {
    Language.RU: (
        "января",
        "февраля",
        "марта",
        "апреля",
        "мая",
        "июня",
        "июля",
        "августа",
        "сентября",
        "октября",
        "ноября",
        "декабря",
    ),
    Language.EN: (
        "January",
        "February",
        "March",
        "April",
        "May",
        "June",
        "July",
        "August",
        "September",
        "October",
        "November",
        "December",
    ),
}
