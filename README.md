# Digital Urpaq — Запуск без Docker

## Требования
- Python 3.11+
- Node.js 18+
- PostgreSQL (установленный локально)

## 1. База данных (PostgreSQL)
Создай БД:
```sql
CREATE DATABASE urpaq_db;
CREATE USER urpaq WITH PASSWORD 'urpaq123';
GRANT ALL PRIVILEGES ON DATABASE urpaq_db TO urpaq;
```

Или используй пользователя `postgres` с паролем `postgres` — тогда `.env` уже настроен.

## 2. Бэкенд
```bash
cd backend
python -m venv .venv

# Windows:
.venv\Scripts\activate
# Mac/Linux:
source .venv/bin/activate

pip install -r requirements.txt

# Создать таблицы:
alembic upgrade head

# Запустить:
uvicorn app.main:app --reload --port 8000
```

API доступен на: http://localhost:8000
Docs: http://localhost:8000/docs

## 3. Фронтенд
```bash
cd frontend
npm install
npm run dev
```

Сайт доступен на: http://localhost:3000

## Настройка .env (backend/.env)
```
DATABASE_URL=postgresql+asyncpg://postgres:postgres@localhost:5432/urpaq_db
SECRET_KEY=dev-secret-key
CORS_ORIGINS=["http://localhost:3000"]
UPLOAD_DIR=./uploads
```

Замени `postgres:postgres` на своего пользователя/пароль если нужно.
