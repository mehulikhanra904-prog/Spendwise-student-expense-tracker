# SpendWise – Smart Student Expense Tracker

**Track Smart. Spend Better. Save More.**

SpendWise is a responsive full-stack web application designed for college students to log daily expenses in INR (`₹`), manage monthly budgets, visualize spending patterns with interactive charts, and export CSV reports.

---

## Features

- **Secure Authentication:** Registration, login, salted `bcrypt` password hashing, and JWT (`Bearer`) route protection.
- **Dashboard & Live Analytics:** Monthly total expenses, remaining budget, transaction count, highest spending category, Chart.js Monthly Bar Chart, Category Doughnut Chart, and Recent Transactions.
- **Transactions Management:** Add, edit, delete, search, filter by category or date range, and sort by date or amount.
- **Monthly Budget Control:** Set/update monthly limits, track utilization percentage, view suggested daily spend, and see automatic warnings at `80%+` and `100%+`.
- **CSV Reports:** One-click CSV export of expenses (with formula-injection protection for Excel/Sheets).

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Frontend** | HTML5, CSS3, Vanilla JavaScript, Chart.js |
| **Backend** | Python 3.10+, FastAPI, SQLAlchemy 2.0, Pydantic v2 |
| **Database** | SQLite |
| **Auth & Security** | PyJWT, bcrypt, `python-dotenv` |
| **Testing** | Pytest, HTTPX (`TestClient`) |

---

## Project Structure

```text
SpendWise/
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
├── .gitignore
└── README.md
```

---

## Beginner-Friendly Local Setup (Windows PowerShell)

### 1. Create & Activate the Virtual Environment
```powershell
cd backend
py -m venv venv
.\venv\Scripts\Activate.ps1
```
> If PowerShell blocks script activation, run this once first:
> `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`

### 2. Install Backend Dependencies
```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3. Configure Environment Variables (`.env`)
```powershell
Copy-Item .env.example .env
python -c "import secrets; print(secrets.token_urlsafe(32))"
```
Open `backend/.env` and paste the generated random string into `JWT_SECRET_KEY=`.  
*(Never commit `backend/.env` to GitHub — it is ignored by `.gitignore`.)*

### 4. Start the Application
FastAPI serves **both** the REST API and the `frontend/` pages from one server:
```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

Open in your browser:
- **SpendWise Web App:** `http://127.0.0.1:8000/`
- **API Health Check:** `http://127.0.0.1:8000/api/health`
- **Swagger API Docs:** `http://127.0.0.1:8000/docs`

*(Optional: If you prefer running the frontend separately with VS Code Live Server on port `5500`, `frontend/js/api.js` and backend CORS already support `http://127.0.0.1:5500`.)*

---

## Running Tests

From the project root:
```powershell
.\backend\venv\Scripts\python.exe -m pytest backend -v
```
All 16 tests in `backend/tests/` use an isolated temporary SQLite database and never modify your local `backend/spendwise.db`.

---

## Common Troubleshooting

- **`'python'` or `'uvicorn'` is not recognized:** Activate the virtual environment first (`cd backend; .\venv\Scripts\Activate.ps1`), or call `.\backend\venv\Scripts\python.exe` directly.
- **`JWT_SECRET_KEY is not configured properly`:** Replace the placeholder in `backend/.env` with a 16+ character random string and restart `uvicorn`.
- **Database tables missing:** `init_db()` runs automatically on FastAPI startup and creates `backend/spendwise.db` if absent.

---

## Git & GitHub Workflow

```powershell
git init
git status
git add .
git commit -m "Initial commit: SpendWise student expense tracker"
git branch -M main
git remote add origin https://github.com/<your-username>/spendwise-student-expense-tracker.git
git push -u origin main
```
Verify `git status` never lists `backend/.env`, `backend/venv/`, or `backend/spendwise.db`.

---

## Deployment Guide (Production)

Because FastAPI already serves `frontend/` at `/` and `/api/*`, you can deploy SpendWise as **one single service** on platforms like **Render**, **Railway**, or **Fly.io**:

1. **Start Command (from `backend/`):**
   ```bash
   uvicorn app.main:app --host 0.0.0.0 --port $PORT
   ```
2. **Required Environment Variables in Your Host Dashboard:**
   - `APP_ENV=production`
   - `DEBUG=false`
   - `JWT_SECRET_KEY=<generate a new 32+ char random secret>`
   - `CORS_ORIGINS=https://your-app-domain.com`
   - `DATABASE_URL=<your persistent database URL>`
3. **Important Note on SQLite in Cloud Hosting:**
   Free-tier containers on Render/Railway use ephemeral filesystems that reset on redeploy. For persistent cloud data, attach a **persistent disk** for `spendwise.db` or switch `DATABASE_URL` to a managed **PostgreSQL** instance (with `psycopg`).

---

## Documentation

- [Project Overview](docs/PROJECT_OVERVIEW.md)
- [Database Schema](docs/DATABASE_SCHEMA.md)
- [API Documentation](docs/API_DOCUMENTATION.md)
