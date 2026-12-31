# ToDoListAPI

REST API для управления личными задачами. Реализовано на **FastAPI** с использованием **SQLAlchemy**, **PostgreSQL**, **Alembic** и JWT-аутентификации.

## Возможности

- Регистрация пользователей и вход в систему.
- JWT-аутентификация по Bearer-токену.
- Получение информации о текущем пользователе.
- Создание, просмотр, изменение и удаление задач.
- Получение только задач текущего пользователя.
- Пагинация списка задач (`skip`, `limit`).

## Запуск проекта

### Через Docker Compose

1. Клонируйте репозиторий:

   ```bash
   git clone https://github.com/Andrei-afk-cuber/ToDoListAPI.git
   cd ToDoListAPI
   ```

2. Создайте файл `.env` на основе `.env.example` и укажите параметры PostgreSQL и JWT:

   ```bash
   cp .env.example .env
   ```

   Для `SECRET_KEY` задайте собственный секретный ключ.

3. Запустите приложение:

   ```bash
   docker compose up --build
   ```

После запуска API будет доступно по адресу `http://localhost:8000`.

Интерактивная документация Swagger: `http://localhost:8000/docs`.

### Локальный запуск

Установите зависимости:

```bash
pip install -r requirements.txt
```

Создайте и заполните `.env`, затем примените миграции:

```bash
alembic upgrade head
```

Запустите сервер:

```bash
uvicorn app.main:app --reload
```

## API

Во всех примерах используется базовый адрес:

```text
http://localhost:8000
```

Для защищённых эндпоинтов передавайте заголовок:

```text
Authorization: Bearer <ACCESS_TOKEN>
```

### 1. Регистрация пользователя

**POST** `/auth/register`

Создаёт пользователя. Поле `hashed_password` в запросе содержит обычный пароль: приложение самостоятельно хеширует его перед сохранением.

```bash
curl -X POST "http://localhost:8000/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "hashed_password": "my_password"
  }'
```

Пример ответа (`201 Created`):

```json
{
  "email": "user@example.com",
  "id": 1,
  "is_active": true,
  "created_at": "2026-01-01T12:00:00Z"
}
```

### 2. Авторизация

**POST** `/auth/login`

Принимает данные формы `application/x-www-form-urlencoded`. В качестве `username` указывается email пользователя.

```bash
curl -X POST "http://localhost:8000/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=my_password"
```

Пример ответа (`200 OK`):

```json
{
  "access_token": "<ACCESS_TOKEN>",
  "token_type": "bearer"
}
```

Сохраните значение `access_token`: оно понадобится для выполнения защищённых запросов.

### 3. Получение текущего пользователя

**GET** `/auth/me`

```bash
curl -X GET "http://localhost:8000/auth/me" \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

Возвращает публичные данные авторизованного пользователя.

### 4. Создание задачи

**POST** `/tasks`

Обязательные поля: `title` и `description`. `owner_id` можно не передавать — владелец автоматически определяется по токену авторизации.

```bash
curl -X POST "http://localhost:8000/tasks" \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Изучить FastAPI",
    "description": "Разобраться с маршрутизацией и зависимостями"
  }'
```

Пример ответа (`201 Created`):

```json
{
  "title": "Изучить FastAPI",
  "description": "Разобраться с маршрутизацией и зависимостями",
  "id": 1,
  "owner_id": 1
}
```

### 5. Получение списка задач

**GET** `/tasks`

Возвращает задачи текущего пользователя. Поддерживаются параметры пагинации:

- `skip` — количество пропускаемых записей (по умолчанию `0`);
- `limit` — максимальное количество записей (по умолчанию `20`).

```bash
curl -X GET "http://localhost:8000/tasks?skip=0&limit=20" \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

### 6. Получение задачи по ID

**GET** `/tasks/{task_id}`

```bash
curl -X GET "http://localhost:8000/tasks/1" \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

Если задача не найдена или принадлежит другому пользователю, API возвращает `404 Not Found`.

### 7. Изменение задачи

**PATCH** `/tasks/{task_id}`

Можно передавать одно или несколько полей: `title`, `description`, `is_done`.

```bash
curl -X PATCH "http://localhost:8000/tasks/1" \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Изучить FastAPI и SQLAlchemy",
    "description": "Закрепить знания на практике",
    "is_done": true
  }'
```

### 8. Удаление задачи

**DELETE** `/tasks/{task_id}`

```bash
curl -X DELETE "http://localhost:8000/tasks/1" \
  -H "Authorization: Bearer <ACCESS_TOKEN>"
```

Пример ответа (`200 OK`):

```json
{
  "status": "ok"
}
```

## Краткая таблица эндпоинтов

| Метод | Эндпоинт | Назначение | Авторизация |
|---|---|---|---|
| `POST` | `/auth/register` | Регистрация пользователя | Нет |
| `POST` | `/auth/login` | Получение access-токена | Нет |
| `GET` | `/auth/me` | Текущий пользователь | Да |
| `POST` | `/tasks` | Создание задачи | Да |
| `GET` | `/tasks` | Список своих задач | Да |
| `GET` | `/tasks/{task_id}` | Получение задачи | Да |
| `PATCH` | `/tasks/{task_id}` | Изменение задачи | Да |
| `DELETE` | `/tasks/{task_id}` | Удаление задачи | Да |

## Запуск тестов

При настроенной тестовой базе данных:

```bash
pytest
```

## Технологии

- Python
- FastAPI
- SQLAlchemy (async)
- PostgreSQL
- Alembic
- Pydantic
- JWT
- Pytest
- Docker / Docker Compose
