# Проект №2: Todo API с аутентификацией
## 🎯 Что должно получиться

Многопользовательский сервис задач. Каждый пользователь регистрируется, логинится, получает JWT-токен и может управлять **только своими** задачами. Чужие задачи не видны и недоступны.

## 📋 Функциональные требования (MVP)

**Аутентификация:**
1. `POST /auth/register` — регистрация (email + password), возвращает созданного пользователя (без пароля!)
2. `POST /auth/login` — логин (email + password), возвращает JWT access-токен
3. `GET /auth/me` — возвращает текущего пользователя по токену

**Задачи (все требуют авторизации):**
4. `POST /tasks` — создать задачу
5. `GET /tasks` — список своих задач (с пагинацией)
6. `GET /tasks/{id}` — одна задача (только своя!)
7. `PATCH /tasks/{id}` — обновить задачу (только свою)
8. `DELETE /tasks/{id}` — удалить задачу (только свою)

**Модель задачи:**
- `id`, `title`, `description` (опционально), `is_done` (bool, default false), `created_at`, `updated_at`, `owner_id` (FK на users)

**Опционально (после MVP):**
- Refresh-токены (access + refresh, разное время жизни)
- Фильтрация задач (`?is_done=true`, `?search=...`)
- Сортировка (`?sort=created_at&order=desc`)
- Soft delete (`deleted_at`)
- Роли (admin может видеть всё)

## 🧱 Стек

Всё то же, что в первом проекте, плюс:

- **`passlib[bcrypt]`** или **`pwdlib[argon2]`** — хеширование паролей
- **`python-jose[cryptography]`** или **`pyjwt`** — JWT
- **`python-multipart`** — нужен для `OAuth2PasswordRequestForm` (form-data логин)

> ⚠️ **Важно про `passlib`**: библиотека давно не обновлялась, и с новыми версиями `bcrypt` (4.x) бывают конфликты. Сейчас сообщество всё чаще рекомендует **`pwdlib`** с **argon2** или **`bcrypt`** напрямую. Для pet-проекта возьми `pwdlib[argon2]` — современно и без сюрпризов. Если хочешь классику из туториалов FastAPI — `passlib[bcrypt]`, но зафиксируй версию `bcrypt<4.1`.

## 🗄️ Схема БД

```
users
├── id             BIGSERIAL PK
├── email          VARCHAR(255) UNIQUE NOT NULL
├── hashed_password VARCHAR(255) NOT NULL
├── is_active      BOOLEAN DEFAULT true
└── created_at     TIMESTAMPTZ DEFAULT now()

tasks
├── id             BIGSERIAL PK
├── title          VARCHAR(255) NOT NULL
├── description    TEXT NULL
├── is_done        BOOLEAN DEFAULT false
├── owner_id       BIGINT NOT NULL FK → users.id (ON DELETE CASCADE)
├── created_at     TIMESTAMPTZ DEFAULT now()
└── updated_at     TIMESTAMPTZ DEFAULT now()
```

Индексы: `users.email` (unique), `tasks.owner_id` (для быстрой выборки задач пользователя).

## 🔑 Ключевые технические решения

**1. Хеширование паролей**
- Argon2 (через `pwdlib`) — современный стандарт, рекомендую
- Bcrypt — классика, но есть нюансы с длиной и версиями
- **Никогда** не храни пароль в открытом виде, не логируй его, не возвращай в API

**2. JWT-токен**
- Payload: `{"sub": str(user.id), "exp": ...}` — `sub` должен быть строкой (стандарт JWT)
- Алгоритм: `HS256` для pet-проекта (секрет в `.env`)
- Время жизни: 30–60 минут для access-токена
- Секрет: `SECRET_KEY` в `.env`, генери через `openssl rand -hex 32`

**3. Получение текущего пользователя через `Depends`**

Это ключевой паттерн FastAPI. Ты создаёшь зависимость `get_current_user`, которая:
- Достаёт токен из заголовка `Authorization: Bearer <token>`
- Декодирует, проверяет подпись и `exp`
- Достаёт пользователя из БД
- Возвращает его или кидает `401`

Использование:

```python
@router.get("/tasks")
async def list_tasks(current_user: User = Depends(get_current_user)): ...
```

`OAuth2PasswordBearer` из `fastapi.security` даёт тебе готовый механизм и автоматически добавляет кнопку "Authorize" в Swagger UI — приятный бонус.

**4. Изоляция данных — самое важное**

Каждый запрос к задачам **обязан** фильтроваться по `owner_id == current_user.id`. Это не «добавлю потом» — это с первого дня. Иначе получишь классическую уязвимость IDOR (Insecure Direct Object Reference), когда пользователь A читает задачи пользователя B, подставив чужой `id`.

Правильный паттерн:

```python
# ❌ ПЛОХО — можно получить чужую задачу
task = await session.get(Task, task_id)

# ✅ ХОРОШО — фильтруем по owner_id
stmt = select(Task).where(Task.id == task_id, Task.owner_id == current_user.id)
task = (await session.execute(stmt)).scalar_one_or_none()
if not task:
    raise HTTPException(404)  # 404, а не 403 — не раскрываем существование
```

Заметь: возвращаем **404**, а не **403**, когда задача чужая. Это скрывает от атакующего сам факт существования задачи — стандартная практика.

**5. Логин через OAuth2PasswordRequestForm**
FastAPI-туториалы используют `OAuth2PasswordRequestForm` (form-data с полями `username`/`password`). Это нужно для совместимости со Swagger UI. Но `username` там — это твой `email`. Альтернатива — свой JSON-эндпоинт `{email, password}`, но тогда кнопка Authorize в Swagger не заработает «из коробки». Для обучения возьми `OAuth2PasswordRequestForm` — увидишь, как FastAPI дружит со стандартом OAuth2.

## 🗂️ Структура проекта

```
todo-api/
├── app/
│   ├── main.py
│   ├── config.py              # + SECRET_KEY, ALGORITHM, ACCESS_TOKEN_EXPIRE_MINUTES
│   ├── database.py            # без изменений
│   ├── models.py              # User, Task
│   ├── schemas.py             # UserCreate, UserRead, TaskCreate, TaskRead, Token
│   ├── security.py            # хеширование, создание/декодирование JWT
│   ├── dependencies.py        # get_current_user
│   ├── crud/
│   │   ├── users.py
│   │   └── tasks.py
│   ├── services/
│   │   └── auth.py            # регистрация, логин
│   └── routers/
│       ├── auth.py
│       └── tasks.py
├── alembic/
├── tests/
│   ├── conftest.py            # фикстуры: клиент, тестовый юзер, токен
│   ├── test_auth.py
│   └── test_tasks.py
├── docker-compose.yml
├── Dockerfile
└── .env.example
```

Обрати внимание на новое: `security.py`, `dependencies.py` и разделение `crud/` по доменам. Это уже более «взрослая» структура.

## 🚀 План по шагам

**Этап 1 — модели и миграции (день 1)**
1. Добавь `User` и `Task` в `models.py`
2. Сгенерируй миграцию Alembic, проверь схему в БД
3. Убедись, что FK и индексы на месте

**Этап 2 — безопасность (день 1–2)**
4. `security.py`: `hash_password`, `verify_password`, `create_access_token`, `decode_token`
5. Напиши **юнит-тесты на security** до всего остального — это быстро и сразу выявит баги
6. Проверь, что хеш пароля не совпадает с паролем, а `verify` возвращает `True` для верного пароля

**Этап 3 — аутентификация (день 2)**
7. `POST /auth/register` — с проверкой уникальности email
8. `POST /auth/login` — с `OAuth2PasswordRequestForm`, возврат `{"access_token": ..., "token_type": "bearer"}`
9. `dependencies.py::get_current_user` — декодирование токена, загрузка юзера
10. `GET /auth/me` — проверка, что зависимость работает

**Этап 4 — задачи (день 2–3)**
11. CRUD-эндпоинты задач **с обязательной фильтрацией по `owner_id`**
12. Пагинация (`?skip=0&limit=20`) в `GET /tasks`
13. Обработка 404 для чужих/несуществующих задач

**Этап 5 — тесты (день 3)**
14. Тест: регистрация → логин → создание задачи → получение списка
15. **Тест на изоляцию**: юзер A создаёт задачу, юзер B пытается её получить → 404
16. Тест: невалидный токен → 401, истёкший токен → 401, без токена → 401

**Этап 6 — инфраструктура (день 3–4)**
17. Обнови Dockerfile/compose (ничего нового, но проверь)
18. CI: линт + тесты
19. README с примерами curl-запросов

**Этап 7 — усложнения (по желанию)**
20. Refresh-токены
21. Фильтры и сортировка
22. Rate limiting на `/auth/login` (защита от брутфорса)

## ✅ Чек-лист "я всё сделал правильно"

- [ ] Пароль **никогда** не возвращается в API-ответах (проверь `UserRead` — там нет `hashed_password`)
- [ ] Пароль **никогда** не логируется
- [ ] Хеш пароля != пароль (проверь в БД глазами)
- [ ] JWT содержит `exp`, и просроченный токен даёт 401
- [ ] Токен с неверной подписью (подменённый `SECRET_KEY`) даёт 401
- [ ] Пользователь A не может читать/менять/удалять задачи B (тест!)
- [ ] При попытке доступа к чужой задаче — **404**, а не 403
- [ ] `SECRET_KEY` в `.env`, не в коде, не в git
- [ ] `/tasks` без токена → 401
- [ ] Регистрация с существующим email → 409 или 400 (осознанно выбери)
- [ ] Есть тест на полный флоу: register → login → CRUD

## 📚 Что подтянуть параллельно

- **OAuth2 + JWT** — прочитай стандарт хотя бы по верхам (что такое access/refresh, зачем `exp`)
- **`fastapi.security`** — `OAuth2PasswordBearer`, `OAuth2PasswordRequestForm`
- **`pwdlib`** или **`passlib`** — документация по хешированию
- **`python-jose`** / **`pyjwt`** — encode/decode, обработка `ExpiredSignatureError`, `JWTError`
- **IDOR** — почитай про эту уязвимость, она #1 в OWASP API Security Top 10
- **`pytest` фикстуры с scope** — `session`/`function`, чтобы не поднимать приложение на каждый тест

## 💡 Главные ловушки, в которые ты, скорее всего, попадёшь

1. **`sub` в JWT должен быть строкой.** `{"sub": user.id}` с int может работать в encode, но упадёт при decode в некоторых библиотеках. Всегда `str(user.id)`.
2. **`OAuth2PasswordRequestForm` требует `python-multipart`.** Забудешь — получишь `RuntimeError: Form data requires "python-multipart"`.
3. **`exp` в JWT — это Unix timestamp, а не `datetime`.** `jose` умеет принимать `datetime`, но лучше явно `datetime.now(timezone.utc) + timedelta(...)`, а не `utcnow()` (naive datetime — источник багов).
4. **Не возвращай `hashed_password` в схеме `UserRead`.** Используй `model_config = ConfigDict(from_attributes=True)` и явно перечисли поля, либо отдельную «публичную» схему.
5. **Тесты на изоляцию данных — не пропускай.** Это буквально то, что отличает «сделал CRUD» от «сделал безопасный CRUD».
