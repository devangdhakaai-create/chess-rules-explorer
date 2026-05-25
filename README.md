# ♟ Chess Rules App — Micro Project

Stack: **FastAPI + React + PostgreSQL**
Concepts learned from: GSSoC Checkora issue #1157

## Features
- Browse all chess rules
- Search rules by keyword (POST /search)
- Bookmark rules (toggle via API)
- Filter by category & difficulty
- Expand cards for key points

## Run Backend
```bash
cd backend
pip install fastapi uvicorn
uvicorn main:app --reload
# API runs at http://localhost:8000
# Docs at http://localhost:8000/docs
```

## Run Frontend
```bash
cd frontend
npm install
npm run dev
# React runs at http://localhost:5173
```

## API Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /rules | All rules (filter by category/difficulty) |
| GET | /rules/{slug} | Single rule |
| POST | /search | Search rules |
| GET | /bookmarks | Get bookmarks |
| POST | /bookmarks | Toggle bookmark |

## PostgreSQL Setup (Production)
Uncomment SQLAlchemy code in main.py and set:
```
DATABASE_URL = "postgresql://user:password@localhost/chessrules"
```
