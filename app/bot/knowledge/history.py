from app.bot.topic import Category, Topic, answer, bilingual

HISTORY_GROUP = "history"

HISTORY_WORDS = (
    "когда появился",
    "когда появилась",
    "когда появилось",
    "когда появились",
    "когда создан",
    "когда создана",
    "когда создали",
    "когда придумали",
    "когда вышел",
    "когда вышла",
    "год создания",
    "в каком году",
    "кто создал",
    "кто придумал",
    "история",
    "when was",
    "when were",
    "when did",
    "who created",
    "who invented",
    "history",
    "invented",
    "created",
    "released",
)

HTML_NAMES = ("html", "html5", "хтмл")
CSS_NAMES = ("css", "css3", "цсс")
JS_NAMES = ("javascript", "java script", "js", "джаваскрипт", "джава скрипт", "джс")
TS_NAMES = ("typescript", "type script", "ts", "тайпскрипт", "тайп скрипт", "тс")
FRONTEND_NAMES = ("frontend", "front end", "фронтенд", "фронт энд", "фронт")

HISTORY = (
    Topic(
        key="history_html",
        category=Category.HISTORY,
        titles=bilingual("когда появился html", "when was html created"),
        keywords=HISTORY_WORDS,
        required_any=HTML_NAMES,
        group=HISTORY_GROUP,
        answers=answer(
            ru="HTML: первую версию описал Тим Бернерс-Ли в CERN в 1991 году. HTML 2.0 вышел в 1995 году, а HTML5 стал рекомендацией W3C в 2014 году.",
            en="HTML: the first version was described by Tim Berners-Lee at CERN in 1991. HTML 2.0 was published in 1995, and HTML5 became a W3C Recommendation in 2014.",
        ),
    ),
    Topic(
        key="history_css",
        category=Category.HISTORY,
        titles=bilingual("когда появился css", "when was css created"),
        keywords=HISTORY_WORDS,
        required_any=CSS_NAMES,
        group=HISTORY_GROUP,
        answers=answer(
            ru="CSS: идею предложил Хокон Виум Ли в 1994 году, первая спецификация CSS1 вышла в декабре 1996 года.",
            en="CSS: the idea was proposed by Hakon Wium Lie in 1994, and the first specification, CSS1, was released in December 1996.",
        ),
    ),
    Topic(
        key="history_js",
        category=Category.HISTORY,
        titles=bilingual("когда появился js", "when was js created"),
        keywords=HISTORY_WORDS,
        required_any=JS_NAMES,
        group=HISTORY_GROUP,
        answers=answer(
            ru="JavaScript: создан Бренданом Айком в компании Netscape в 1995 году примерно за 10 дней. Сначала назывался Mocha, потом LiveScript. В 1997 году язык стандартизировали как ECMAScript.",
            en="JavaScript: created by Brendan Eich at Netscape in 1995 in about 10 days. It was first called Mocha, then LiveScript. In 1997 the language was standardized as ECMAScript.",
        ),
    ),
    Topic(
        key="history_ts",
        category=Category.HISTORY,
        titles=bilingual("когда появился typescript", "when was typescript created"),
        keywords=HISTORY_WORDS,
        required_any=TS_NAMES,
        group=HISTORY_GROUP,
        answers=answer(
            ru="TypeScript: представлен компанией Microsoft в октябре 2012 года, главный автор — Андерс Хейлсберг.",
            en="TypeScript: introduced by Microsoft in October 2012, the lead author is Anders Hejlsberg.",
        ),
    ),
    Topic(
        key="history_overview",
        category=Category.HISTORY,
        titles=bilingual("история фронтенда", "frontend history"),
        keywords=HISTORY_WORDS,
        required_any=FRONTEND_NAMES,
        answers=answer(
            ru="Хронология фронтенда: 1991 — HTML, 1995 — JavaScript, 1996 — CSS1, 2012 — TypeScript, 2014 — HTML5 как стандарт W3C. Спроси про конкретную технологию, например «когда появился css».",
            en="Frontend timeline: 1991 HTML, 1995 JavaScript, 1996 CSS1, 2012 TypeScript, 2014 HTML5 as a W3C standard. Ask about a specific technology, for example \"when was css created\".",
        ),
    ),
)
