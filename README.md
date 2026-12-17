#  чат-бот поддержки по фронтенду и бэкенду

Учебное веб-приложение: пользователь регистрируется, входит и задаёт боту вопросы про HTML, CSS, JavaScript, HTTP, SQL, FastAPI и другие темы. Бот отвечает по базе знаний (около 60 тем на русском и английском), все сообщения сохраняются в PostgreSQL.

- Backend: FastAPI, SQLAlchemy 2 (async), Alembic, Pydantic, JWT, bcrypt.
- Frontend: HTML5, CSS3 (переменные, псевдоклассы и псевдоэлементы, адаптивность), JavaScript-модули, fetch и async/await, localStorage. Его отдаёт тот же сервер, поэтому отдельный запуск и CORS не нужны.
- Тесты: pytest, временная база SQLite, фикстуры.

## Требования

- Python 3.11 или новее
- PostgreSQL 14 или новее, проверено на 16 (удобно работать через pgAdmin)

## Структура проекта

```
app/
  main.py                приложение для uvicorn
  application.py         сборка приложения (create_app)
  api/                   роутеры, зависимости, обработчики ошибок, логирование запросов
  core/                  настройки, база данных, безопасность, исключения, логирование
  models/                SQLAlchemy-модели: User, ChatSession, Message
  schemas/               Pydantic-схемы запросов и ответов
  repositories/          работа с базой данных
  services/              бизнес-логика: AuthService, ChatService
  bot/                   движок бота и база знаний (knowledge/)
alembic/                 миграции
static/                  frontend (index.html, css/, js/)
tests/                   автотесты
```

## Установка

### 1. Виртуальное окружение и зависимости

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
```

Если PowerShell запрещает запуск скрипта, один раз выполните `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`.

macOS и Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
```

В VS Code выберите интерпретатор из `.venv`: Ctrl+Shift+P, затем «Python: Select Interpreter».

### 2. База данных PostgreSQL

Через psql:

```sql
CREATE USER chatbot WITH PASSWORD 'chatbot';
CREATE DATABASE chatbot_support OWNER chatbot;
```

Через pgAdmin 4: Login/Group Roles, создайте роль `chatbot` с паролем и правом Can login; затем Databases, создайте базу `chatbot_support` с владельцем `chatbot`.

### 3. Настройки

Скопируйте `.env.example` в `.env` (Windows: `copy .env.example .env`) и замените `SECRET_KEY` на случайную строку:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

| Переменная | Назначение |
|---|---|
| `DATABASE_URL` | Адрес базы, формат `postgresql+asyncpg://пользователь:пароль@хост:порт/база` |
| `SECRET_KEY` | Ключ подписи JWT, не короче 32 символов |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Срок жизни токена, по умолчанию 60 |
| `CORS_ORIGINS` | Список адресов через запятую, нужен только если frontend открыт с другого адреса |
| `LOG_LEVEL`, `LOG_FILE` | Уровень и файл логов (пустой `LOG_FILE` отключает запись в файл) |

### 4. Миграции

База создаётся только миграциями:

```bash
alembic upgrade head
```

Проверить, что модели и миграции совпадают: `alembic check`.

### 5. Запуск

```bash
uvicorn app.main:app --reload
```

- Сайт: http://127.0.0.1:8000
- Swagger UI: http://127.0.0.1:8000/docs
- ReDoc: http://127.0.0.1:8000/redoc

## Примеры запросов

В Swagger UI нажмите Authorize и вставьте токен из `/auth/login`. Ниже те же запросы через curl (bash).

Регистрация:

```bash
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username": "anna", "password": "correct-horse-battery"}'
```

Вход, в ответе `access_token`:

```bash
curl -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username": "anna", "password": "correct-horse-battery"}'
```

Новая сессия чата:

```bash
curl -X POST http://127.0.0.1:8000/chat/session \
  -H "Authorization: Bearer <access_token>"
```

Сообщение боту:

```bash
curl -X POST http://127.0.0.1:8000/chat/message \
  -H "Authorization: Bearer <access_token>" \
  -H "Content-Type: application/json" \
  -d '{"session_id": "<id сессии>", "text": "что такое flexbox"}'
```

История диалога:

```bash
curl http://127.0.0.1:8000/chat/history/<id сессии> \
  -H "Authorization: Bearer <access_token>"
```

PowerShell:

```powershell
$body = @{ username = "anna"; password = "correct-horse-battery" } | ConvertTo-Json
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/auth/register -ContentType "application/json" -Body $body
$token = (Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/auth/login -ContentType "application/json" -Body $body).access_token
Invoke-RestMethod -Method Post -Uri http://127.0.0.1:8000/chat/session -Headers @{ Authorization = "Bearer $token" }
```

## Эндпоинты

| Метод и путь | Доступ | Описание | Ошибки |
|---|---|---|---|
| `POST /auth/register` | открыт | Регистрация, 201 | 409 имя занято, 422 неверные данные |
| `POST /auth/login` | открыт | Вход, возвращает JWT | 401 неверная пара логин и пароль, 422 |
| `POST /chat/session` | JWT | Новая сессия, 201 | 401 |
| `POST /chat/message` | JWT | Сообщение боту, сохраняет пару сообщений | 401, 403 чужая сессия, 404 нет сессии, 422 пустой текст или неверный ID |
| `GET /chat/history/{session_id}` | JWT | История диалога | 401, 403, 404, 422 |

Все ошибки возвращаются в виде `{"detail": "..."}`; ошибки валидации дополнительно содержат список `errors` с полями.

## Тесты

```bash
python -m pytest
```

Тесты используют временную базу SQLite (создаётся в временной папке и удаляется), PostgreSQL для них не нужен. Покрыто: регистрация и вход, хэширование пароля, создание сессии, отправка сообщения с сохранением обоих сообщений, история, права доступа, валидация, логика бота, применение миграций на пустой базе.

## Логи

Запросы и ошибки пишутся в консоль и в файл `logs/app.log` (ротация по размеру). Пароли и токены в логи не попадают.

## Частые проблемы

| Проблема | Причина | Решение |
|---|---|---|
| `connection refused` при миграции или запуске | PostgreSQL не запущен или неверный `DATABASE_URL` | Запустите службу PostgreSQL, проверьте пользователя, пароль, порт и имя базы |
| `password authentication failed` | Пароль в `.env` не совпадает с паролем роли | Задайте пароль роли заново или поправьте `.env` |
| `ValidationError` для `secret_key` при запуске | `SECRET_KEY` короче 32 символов или нет `.env` | Создайте `.env` и сгенерируйте ключ |
| Белая страница, в консоли браузера ошибка про MIME type | Страница открыта как файл, а не через сервер | Открывайте http://127.0.0.1:8000 |
| `relation "users" does not exist` | Не применены миграции | `alembic upgrade head` |
