# SpendWise – Smart Student Expense Tracker

> **Track Smart. Spend Better. Save More.**

SpendWise is a full-stack, responsive web application built for college students to track daily expenses in INR (`₹`), manage monthly budgets, visualize spending patterns with live database-backed charts, and export CSV expense reports.

- **Repository:** https://github.com/mehulikhanra904-prog/Spendwise-student-expense-tracker
- **Live Demo:** *Deploy via [Render Blueprint](#1-one-click-deploy-on-render-recommended) using [`render.yaml`](render.yaml) and replace this line with your `https://<your-app>.onrender.com` URL.*

---

## Table of Contents

1. [Key Features](#key-features)
2. [Technology Stack](#technology-stack)
3. [Application Pages](#application-pages)
4. [Database Schema](#database-schema)
5. [REST API Endpoints](#rest-api-endpoints)
6. [Security & Validation](#security--validation)
7. [Project Structure](#project-structure)
8. [Local Setup (Windows PowerShell)](#local-setup-windows-powershell)
9. [Running Automated Tests](#running-automated-tests)
10. [Deployment Guide](#deployment-guide)
11. [Additional Documentation](#additional-documentation)

---

## Key Features

- **User Accounts & Authentication:** Student registration and login with salted `bcrypt` password hashing and stateless JWT (`Bearer`) authentication.
- **Interactive Dashboard:**
  - Total Monthly Expenses (`₹`)
  - Remaining Monthly Budget (`₹`)
  - Monthly Transaction Count
  - Highest Spending Category
  - **Monthly Expense Bar Chart** and **Category-wise Doughnut Chart** powered by Chart.js and live SQLite queries
  - Recent Transactions table and automatic budget warning banner
- **Full Expense Management (CRUD):**
  - Add, edit, and delete transactions with Title, Amount (INR), Category, Date, and Description
  - Debounced keyword search, category filter, date-range filter, and sorting by date or amount
- **Monthly Budget Tracking:**
  - Set and update monthly spending limits per month/year
  - Live utilization progress bar, remaining balance, days left in the month, and suggested daily limit
  - Warning alerts at `80%+` (`Approaching Limit`) and `100%+` (`Exceeded`)
- **CSV Report Export:** One-click download of expense history as UTF-8 CSV (with spreadsheet formula-injection protection).

---

## Technology Stack

| Layer | Technology |
|---|---|
| **Frontend** | HTML5, CSS3 (Custom Properties, Flexbox, Grid), Vanilla JavaScript, Chart.js |
| **Backend** | Python 3.10+, FastAPI, SQLAlchemy 2.0, Pydantic v2 |
| **Database** | SQLite (`PRAGMA foreign_keys=ON`) |
| **Authentication** | PyJWT (`HS256`), `bcrypt`, `python-dotenv` |
| **Testing** | Pytest, HTTPX (`TestClient`) |

---

## Application Pages

| Page | File | Purpose |
|---|---|---|
| **Landing Page** | `frontend/index.html` | Introduction, features, 3-step workflow, categories, Login & Register links |
| **Register** | `frontend/register.html` | Account creation with Full Name, Email, Password, Confirm Password & validation |
| **Login** | `frontend/login.html` | Email/password sign-in with inline error handling |
| **Dashboard** | `frontend/dashboard.html` | KPI cards, budget alert banner, Chart.js analytics, recent transactions |
| **Transactions** | `frontend/transactions.html` | Add/Edit/Delete modals, search, filters, sorting, CSV export |
| **Budget** | `frontend/budget.html` | Set/update monthly limits, utilization bar, warnings, saved budget history |

---

## Database Schema

SpendWise uses three relational SQLite tables (`backend/spendwise.db`):

1. **`users`**: `id`, `name`, `email` (`UNIQUE`), `hashed_password`, `created_at`
2. **`expenses`**: `id`, `user_id` (`FK -> users.id ON DELETE CASCADE`), `title`, `amount` (`> 0`), `category`, `description`, `expense_date`, `created_at`
3. **`budgets`**: `id`, `user_id` (`FK -> users.id ON DELETE CASCADE`), `monthly_limit` (`> 0`), `month` (`1–12`), `year` (`2000–2100`), `created_at`, `UNIQUE(user_id, month, year)`

See [docs/DATABASE_SCHEMA.md](docs/DATABASE_SCHEMA.md) for full column types and constraints.

---

## REST API Endpoints

| Group | Method & Path | Description |
|---|---|---|
| **Health** | `GET /api/health` | Server, SQLite connection, and JWT config check |
| **Auth** | `POST /api/auth/register` | Register a new account and receive JWT |
| **Auth** | `POST /api/auth/login` | Authenticate user and receive JWT |
| **Auth** | `GET /api/auth/me` | Get current authenticated user profile |
| **Expenses** | `POST /api/expenses` | Create a new expense |
| **Expenses** | `GET /api/expenses` | List, search, filter, and sort user expenses |
| **Expenses** | `GET /api/expenses/{id}` | Fetch a single expense |
| **Expenses** | `PUT /api/expenses/{id}` | Update an expense |
| **Expenses** | `DELETE /api/expenses/{id}` | Delete an expense |
| **Budget** | `POST /api/budget` | Create a monthly budget |
| **Budget** | `GET /api/budget` | Get active month budget status + saved history |
| **Budget** | `PUT /api/budget/{id}` | Update an existing monthly budget limit |
| **Analytics** | `GET /api/analytics/monthly` | 12-month expense totals for bar chart |
| **Analytics** | `GET /api/analytics/category` | Category breakdown & percentages for doughnut chart |
| **Analytics** | `GET /api/analytics/summary` | Dashboard KPIs & budget warning status |
| **Reports** | `GET /api/reports/export-csv` | Download filtered expenses as CSV |

Interactive API docs are available at `/docs` (Swagger UI) and `/redoc`. See [docs/API_DOCUMENTATION.md](docs/API_DOCUMENTATION.md) for full request/response examples.

---

## Security & Validation

- Passwords are salted and hashed with `bcrypt` and never returned in API responses.
- `JWT_SECRET_KEY` is loaded from environment variables / `backend/.env` (never hardcoded).
- Every expense, budget, analytics, and CSV query filters strictly by `user_id == current_user.id`.
- Pydantic v2 validates types, positive amounts, valid categories, and date ranges on every request.
- CSV export neutralizes leading `=`, `+`, `-`, `@`, `\t`, `\r` characters to prevent spreadsheet formula injection.
- Frontend DOM rendering uses `textContent` instead of `innerHTML` for all user-provided strings.

---

## Project Structure

```text
Spendwise-student-expense-tracker/
├── frontend/
│   ├── index.html, login.html, register.html
│   ├── dashboard.html, transactions.html, budget.html
│   ├── css/ (style.css, dashboard.css, forms.css, responsive.css)
│   ├── js/ (main.js, api.js, auth.js, dashboard.js, transactions.js, budget.js)
│   └── assets/ (images/, icons/)
├── backend/
│   ├── app/
│   │   ├── main.py, config.py
│   │   ├── database/database.py
│   │   ├── models/ (user.py, expense.py, budget.py)
│   │   ├── schemas/ (user_schema.py, expense_schema.py, budget_schema.py)
│   │   ├── services/ (expense_service.py, analytics_service.py, report_service.py)
│   │   └── routes/ (auth.py, expenses.py, budget.py, analytics.py)
│   ├── tests/ (test_auth.py, test_expenses.py, test_budget.py)
│   ├── pytest.ini
│   ├── requirements.txt
│   └── .env.example
├── docs/
│   ├── PROJECT_OVERVIEW.md
│   ├── DATABASE_SCHEMA.md
│   └── API_DOCUMENTATION.md
├── render.yaml
├── .gitignore
└── README.md
```

---

## Local Setup (Windows PowerShell)

### 1. Create and activate the virtual environment
```powershell
cd backend
py -m venv venv
.\venv\Scripts\Activate.ps1
```
> If PowerShell blocks script activation, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, then retry.

### 2. Install dependencies
```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure environment variables
```powershell
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(32))"
```
Open `backend/.env` and paste the generated string into `JWT_SECRET_KEY=`.

### 4. Start the server
FastAPI serves both the API (`/api/*`) and the frontend (`/`):
```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Open in your browser:
- **App:** `http://127.0.0.1:8000/`
- **Health:** `http://127.0.0.1:8000/api/health`
- **Swagger UI:** `http://127.0.0.1:8000/docs`

---

## Running Automated Tests

From the project root:
```powershell
.\backend\venv\Scripts\python.exe -m pytest backend -v
```
All **16** tests (`test_auth.py`, `test_expenses.py`, `test_budget.py`) run against isolated temporary SQLite databases and leave your local `backend/spendwise.db` untouched.

---

## Deployment Guide

Because FastAPI serves `frontend/` at `/` and the API at `/api/*`, SpendWise deploys as **one unified web service**.

### 1. One-Click Deploy on Render (Recommended)
A [`render.yaml`](render.yaml) blueprint is included in the repository root:
1. Sign in to [Render](https://render.com/) with your GitHub account.
2. Click **New +** → **Blueprint** (or **Web Service**) and select `mehulikhanra904-prog/Spendwise-student-expense-tracker`.
3. Render reads `render.yaml` automatically (`rootDir: backend`, `pip install -r requirements.txt`, `uvicorn app.main:app --host 0.0.0.0 --port $PORT`, `JWT_SECRET_KEY` auto-generated).
4. Once deployed, update `CORS_ORIGINS` in Render's Environment tab to match your exact `https://<your-service>.onrender.com` URL and add that live URL to the **Live Demo** line at the top of this README.

### 2. Cloud Database Persistence Note
Free-tier cloud containers use ephemeral local storage (SQLite files reset when the container restarts). For persistent production storage, attach a persistent disk for `spendwise.db` or set `DATABASE_URL` to a managed PostgreSQL database.

---

## Additional Documentation

- [Project Overview](docs/PROJECT_OVERVIEW.md)
- [Database Schema](docs/DATABASE_SCHEMA.md)
- [API Documentation](docs/API_DOCUMENTATION.md)
