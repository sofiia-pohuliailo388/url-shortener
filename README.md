# 🔗 URL Shortener

A production-grade URL shortening service built with **FastAPI**, **PostgreSQL**, and **async SQLAlchemy**. Includes click analytics with a 7-day bar chart dashboard.

## ✨ Features

- **Shorten URLs** — generates a 7-character random code
- **Custom aliases** — e.g. `localhost:8000/my-link`
- **Click statistics** — total, today, this week, per-day chart
- **Link expiry** — optional expiration datetime
- **Async throughout** — FastAPI + asyncpg + SQLAlchemy async

## 🛠 Tech Stack

| Layer       | Technology                       |
|-------------|----------------------------------|
| API         | FastAPI 0.115                    |
| Database    | PostgreSQL + asyncpg             |
| ORM         | SQLAlchemy 2.0 (async)           |
| Validation  | Pydantic v2                      |
| Frontend    | Vanilla JS + Jinja2 template     |
| Server      | Uvicorn                          |

## 🚀 Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/you/url-shortener
cd url-shortener

python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure Environment

```bash
cp .env.example .env
# Edit .env with your PostgreSQL credentials
```

### 3. Create Database

```bash
psql -U postgres -c "CREATE DATABASE url_shortener;"
```

Tables are created automatically on first startup.

### 4. Run

```bash
uvicorn app.main:app --reload
```

Open `http://localhost:8000` in your browser.

## 📖 API Reference

| Method   | Endpoint              | Description                    |
|----------|-----------------------|--------------------------------|
| `POST`   | `/shorten`            | Create a short URL             |
| `GET`    | `/urls`               | List all URLs                  |
| `GET`    | `/{short_code}`       | Redirect to original URL       |
| `DELETE` | `/urls/{short_code}`  | Delete a short URL             |
| `GET`    | `/stats/{short_code}` | Get click statistics           |

### POST /shorten

```json
{
  "original_url": "https://example.com/very/long/path",
  "custom_code": "my-link",       // optional
  "title": "My awesome page",     // optional
  "expires_at": "2025-12-31T23:59:59Z"  // optional
}
```

### GET /stats/{short_code}

```json
{
  "url": { ... },
  "total_clicks": 42,
  "clicks_today": 5,
  "clicks_this_week": 18,
  "recent_clicks": [...],
  "clicks_by_day": [
    { "date": "2024-01-01", "label": "Jan 01", "count": 3 }
  ]
}
```

## 📂 Project Structure

```
url_shortener/
├── app/
│   ├── main.py          # FastAPI app, middleware, lifespan
│   ├── config.py        # Settings via pydantic-settings
│   ├── database.py      # Async engine & session
│   ├── models.py        # SQLAlchemy ORM models (URL, Click)
│   ├── schemas.py       # Pydantic request/response schemas
│   ├── utils.py         # Short code generator
│   └── routers/
│       ├── urls.py      # POST /shorten, GET /urls, redirect, DELETE
│       └── stats.py     # GET /stats/{code}
├── templates/
│   └── index.html       # Frontend UI
├── requirements.txt
├── .env.example
└── README.md
```

## 💡 Interview Talking Points

- **Why FastAPI?** Native async support, automatic OpenAPI docs, Pydantic v2 validation
- **Why async SQLAlchemy?** Non-blocking DB calls — handles many concurrent redirects efficiently
- **Redirect 302 vs 301** — Used 302 (temporary) so clicks are always tracked; 301 gets cached by browsers
- **Short code uniqueness** — UUID-based random generation + DB unique constraint as safety net
- **Click tracking** — Stored per-click with IP, user-agent, referer for rich analytics
