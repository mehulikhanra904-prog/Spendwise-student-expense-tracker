# SpendWise – Project Overview

**Tagline:** *Track Smart. Spend Better. Save More.*

## 1. Purpose

SpendWise is a full-stack student expense tracker built to help college students manage daily spending in INR (`₹`), set monthly budgets, monitor spending patterns, and export CSV expense reports.

## 2. Architecture

SpendWise uses a clean, beginner-friendly 3-tier architecture without unnecessary complexity:

```text
Browser (HTML5 / CSS3 / Vanilla JS / Chart.js)
        │
        ▼  JSON over HTTP + Bearer JWT
FastAPI REST API (Routes → Schemas → Services → SQLAlchemy ORM)
        │
        ▼  SQLite (PRAGMA foreign_keys=ON)
backend/spendwise.db
```

### Frontend (`frontend/`)
- **Pages:** `index.html` (Landing), `register.html`, `login.html`, `dashboard.html`, `transactions.html`, `budget.html`
- **Styling:** `css/style.css`, `css/dashboard.css`, `css/forms.css`, `css/responsive.css`
- **Logic:**
  - `js/main.js` — Shared UI utilities (INR formatter, sidebar drawer, modals, password toggles, toasts)
  - `js/api.js` — Centralized `fetch()` wrapper with automatic JWT headers, error parsing, and CSV download
  - `js/auth.js` — Form validation, login/register handlers, route guards, and sidebar profile loader
  - `js/dashboard.js` — KPI summary cards, budget warning banner, Chart.js bar & doughnut charts, and recent transactions
  - `js/transactions.js` — Add/edit/delete modals, debounced search, category/date filters, amount/date sorting, and CSV export
  - `js/budget.js` — Monthly limit setup/updates, utilization progress bar, warning banners, and saved budget history

### Backend (`backend/app/`)
- **`main.py`** — FastAPI entry point, CORS middleware, lifespan DB initialization, API routers, and static frontend mounting at `/`
- **`config.py`** — Typed environment settings loaded from `backend/.env`
- **`database/database.py`** — SQLAlchemy engine, `SessionLocal`, `get_db()`, `init_db()`, and SQLite foreign-key enforcement
- **`models/`** — SQLAlchemy 2.0 `Mapped` ORM models (`User`, `Expense`, `Budget`)
- **`schemas/`** — Pydantic v2 request/response validation schemas
- **`services/`** — Business logic (`expense_service.py`, `analytics_service.py`, `report_service.py`)
- **`routes/`** — REST endpoints (`auth.py`, `expenses.py`, `budget.py`, `analytics.py`)

## 3. Key Security & Reliability Features

- Passwords hashed with salted **bcrypt** (never stored or returned in plaintext).
- Stateless **JWT (HS256)** authentication with secret key loaded from environment variables.
- Every expense, budget, analytics, and CSV query is strictly filtered by `user_id == current_user.id`.
- CSV exports neutralize leading formula characters (`=`, `+`, `-`, `@`, `\t`, `\r`) to prevent spreadsheet formula injection.
- Frontend renders all user-supplied text via `textContent` (preventing DOM XSS).
