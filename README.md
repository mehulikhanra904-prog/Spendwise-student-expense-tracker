# SpendWise — Smart Student Expense Tracker

> **Track Smart. Spend Better. Save More.**

SpendWise is a full-stack expense-tracking web application designed to help students understand and manage their everyday spending. Users can record transactions, organize expenses by category, set monthly budgets, view spending analytics, and export their records as CSV.

Built with **HTML, CSS, Vanilla JavaScript, FastAPI, SQLAlchemy, and SQLite**.

<p align="center">
  <img alt="Python" src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-Backend-009688?logo=fastapi&logoColor=white">
  <img alt="SQLite" src="https://img.shields.io/badge/Database-SQLite-003B57?logo=sqlite&logoColor=white">
  <img alt="JavaScript" src="https://img.shields.io/badge/JavaScript-Vanilla-F7DF1E?logo=javascript&logoColor=black">
  <img alt="License" src="https://img.shields.io/badge/License-MIT-green.svg">
</p>

---

## Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Screenshots](#screenshots)
- [Tech Stack](#tech-stack)
- [How It Works](#how-it-works)
- [Project Structure](#project-structure)
- [Getting Started](#getting-started)
- [Environment Configuration](#environment-configuration)
- [Running the Application](#running-the-application)
- [API Reference](#api-reference)
- [Testing](#testing)
- [Deployment](#deployment)
- [Security Notes](#security-notes)
- [Future Improvements](#future-improvements)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [License](#license)

## Overview

Managing money while studying can be challenging. Small daily purchases—food, transport, subscriptions, stationery, and entertainment—can add up quickly. SpendWise provides one place to record these expenses and see how they affect a monthly budget.

### The problem

Students often track spending informally or across multiple apps and notes. This makes it difficult to:
- Understand where their money is going.
- Notice spending patterns.
- Stay within a monthly budget.
- Review past transactions.

### The solution

SpendWise brings expense recording, budget tracking, visual summaries, and CSV export together in a simple web application.

**Project type:** Beginner-friendly full-stack web development  
**Primary audience:** College students and individuals who want a simple personal expense tracker  
**Currency display:** Indian Rupees (₹)

## Features

### Account management
- Register with a name, email, and password.
- Log in and receive a JWT access token.
- Access protected endpoints using bearer-token authentication.

### Expense management
- Add, view, edit, and delete transactions.
- Record a title, amount, category, date, and optional description.
- Search transactions and filter by category or date.
- Sort transactions by supported fields.

### Budget management
- Create and update a budget for a selected month and year.
- View spending against the monthly limit.
- See the remaining budget and utilization status.
- Receive a warning when spending approaches or exceeds the limit.

### Dashboard and analytics
- View monthly spending and transaction summaries.
- Identify the highest-spending category.
- Explore monthly totals with a bar chart.
- Explore category distribution with a doughnut chart.
- Review recent transactions.

### CSV export
- Export expense records to a CSV file for offline review and spreadsheet use.

## Screenshots

Screenshots can be added to this section after capturing the running application.

<!--
Add screenshots to a repository folder such as docs/screenshots/ and uncomment:
<p align="center">
  <img src="docs/screenshots/dashboard.png" alt="SpendWise dashboard" width="800">
</p>
-->

## Tech Stack

| Layer | Technology | Purpose |
|---|---|---|
| Frontend | HTML5 | Page structure |
| Styling | CSS3 | Responsive user interface |
| Frontend logic | Vanilla JavaScript | Forms, interactions, and API calls |
| Charts | Chart.js | Expense visualizations |
| Backend | Python + FastAPI | REST API and application logic |
| ORM | SQLAlchemy | Database models and queries |
| Validation | Pydantic | Request and response validation |
| Database | SQLite | Local relational data storage |
| Authentication | JWT + bcrypt | Token-based authentication and password hashing |
| Testing | Pytest + HTTPX | Automated API tests |

## How It Works

1. **Create an account** — register and sign in.
2. **Record expenses** — add transactions with an amount, category, and date.
3. **Set a budget** — choose a monthly spending limit.
4. **Review your dashboard** — view summaries and charts based on saved transactions.
5. **Export your data** — download expense records as CSV when needed.

## Project Structure

```text
Spendwise-student-expense-tracker/
├── frontend/
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── transactions.html
│   ├── budget.html
│   ├── css/
│   │   ├── style.css
│   │   ├── dashboard.css
│   │   ├── forms.css
│   │   └── responsive.css
│   ├── js/
│   │   ├── main.js
│   │   ├── api.js
│   │   ├── auth.js
│   │   ├── dashboard.js
│   │   ├── transactions.js
│   │   └── budget.js
│   └── assets/
│
├── backend/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── database/
│   │   │   └── database.py
│   │   ├── models/
│   │   │   ├── user.py
│   │   │   ├── expense.py
│   │   │   └── budget.py
│   │   ├── schemas/
│   │   │   ├── user_schema.py
│   │   │   ├── expense_schema.py
│   │   │   └── budget_schema.py
│   │   ├── routes/
│   │   │   ├── auth.py
│   │   │   ├── expenses.py
│   │   │   ├── budget.py
│   │   │   └── analytics.py
│   │   └── services/
│   │       ├── expense_service.py
│   │       ├── analytics_service.py
│   │       └── report_service.py
│   ├── tests/
│   │   ├── test_auth.py
│   │   ├── test_expenses.py
│   │   └── test_budget.py
│   ├── .env.example
│   ├── pytest.ini
│   └── requirements.txt
│
├── docs/
│   ├── PROJECT_OVERVIEW.md
│   ├── DATABASE_SCHEMA.md
│   └── API_DOCUMENTATION.md
├── render.yaml
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites

Install the following before starting:

- [Python](https://www.python.org/downloads/) 3.10 or later
- [Git](https://git-scm.com/downloads)
- [Visual Studio Code](https://code.visualstudio.com/) or another code editor
- A modern web browser

### 1. Clone the repository

Open PowerShell or a terminal:

```powershell
git clone https://github.com/mehulikhanra904-prog/Spendwise-student-expense-tracker.git
cd Spendwise-student-expense-tracker
```

### 2. Create a virtual environment

```powershell
cd backend
py -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, you can either use the command below for the current user or run the environment's Python executable directly:

```powershell
Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
```

### 3. Install dependencies

Make sure the terminal is inside the `backend` directory:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Environment Configuration

Create your local environment file from the example:

```powershell
Copy-Item .env.example .env
```

Generate a secure JWT secret:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Open `backend/.env` and replace the placeholder value:

```env
APP_NAME=SpendWise API
APP_ENV=development
DEBUG=true
DATABASE_URL=sqlite:///./spendwise.db

JWT_SECRET_KEY=your-generated-secret-here
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=60

CORS_ORIGINS=http://127.0.0.1:5500,http://localhost:5500,http://127.0.0.1:8000,http://localhost:8000
```

Keep your real `.env` file private. Do not commit it to GitHub.

## Running the Application

From the `backend` directory, with the virtual environment activated, run:

```powershell
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

The FastAPI application serves the frontend and API from the same local server.

Open these addresses:

| Resource | URL |
|---|---|
| SpendWise application | http://127.0.0.1:8000/ |
| API welcome endpoint | http://127.0.0.1:8000/api |
| Health check | http://127.0.0.1:8000/api/health |
| Interactive Swagger documentation | http://127.0.0.1:8000/docs |
| ReDoc API documentation | http://127.0.0.1:8000/redoc |

The database tables are initialized when the application starts.

To stop the server, press `Ctrl + C` in the terminal.

## API Reference

All API routes are implemented in the FastAPI backend. Open **http://127.0.0.1:8000/docs** while the server is running to inspect schemas and try requests interactively.

| Area | Method | Endpoint | Purpose |
|---|---|---|---|
| Health | GET | `/api` | API welcome information |
| Health | GET | `/api/health` | Check server and database |
| Authentication | POST | `/api/auth/register` | Create an account |
| Authentication | POST | `/api/auth/login` | Sign in and receive a token |
| Authentication | GET | `/api/auth/me` | Get the current user |
| Expenses | POST | `/api/expenses` | Create an expense |
| Expenses | GET | `/api/expenses` | List and filter expenses |
| Expenses | GET | `/api/expenses/{id}` | Get one expense |
| Expenses | PUT | `/api/expenses/{id}` | Update an expense |
| Expenses | DELETE | `/api/expenses/{id}` | Delete an expense |
| Budget | POST | `/api/budget` | Create a monthly budget |
| Budget | GET | `/api/budget` | View budget information |
| Budget | PUT | `/api/budget/{id}` | Update a budget |
| Analytics | GET | `/api/analytics/monthly` | Monthly spending totals |
| Analytics | GET | `/api/analytics/category` | Category-wise spending |
| Analytics | GET | `/api/analytics/summary` | Dashboard summary |
| Reports | GET | `/api/reports/export-csv` | Export expenses as CSV |

For detailed request and response information, see [API Documentation](docs/API_DOCUMENTATION.md).

## Testing

Tests are located in `backend/tests/`.

From the repository root, after installing the backend requirements, run:

```powershell
python -m pytest backend/tests -v
```

Or, if you are currently inside the `backend` directory:

```powershell
python -m pytest tests -v
```

The test suite covers authentication, expense operations, and budget functionality. Run the tests locally to see the current pass/fail results.

## Deployment

A Render Blueprint configuration is included in [render.yaml](render.yaml).

General deployment steps:

1. Push the project to your GitHub repository.
2. Sign in to [Render](https://render.com/).
3. Create a new **Blueprint** and connect this repository.
4. Review the service settings loaded from `render.yaml`.
5. Deploy the service.
6. Open the deployed URL and check `/api/health`.

### Important: database persistence

The default database is SQLite. A local SQLite file on an ephemeral hosting filesystem may be lost when the service restarts or is redeployed. For persistent hosted data, configure a persistent disk supported by your hosting plan or migrate to a managed PostgreSQL database.

After deployment, add your real public application URL to this README. Do not publish a demo URL until the deployment is live and tested.

## Security Notes

- Passwords are stored as hashes, not as plain text.
- JWT secrets are configured through environment variables.
- Protected API routes use authentication.
- User-specific data should only be accessible to its owner.
- Input validation is handled by Pydantic schemas.
- Do not commit `.env`, database files containing personal data, or credentials.
- Use HTTPS and a strong, unique secret in production.

## Future Improvements

Possible enhancements for future versions:

- Recurring expense support.
- Custom expense categories.
- Savings goals.
- Monthly PDF reports.
- Import transactions from CSV.
- Dark mode.
- PostgreSQL support for production deployments.
- Improved accessibility and localization.

## Documentation

- [Project Overview](docs/PROJECT_OVERVIEW.md)
- [Database Schema](docs/DATABASE_SCHEMA.md)
- [API Documentation](docs/API_DOCUMENTATION.md)

## Contributing

Suggestions and improvements are welcome.

1. Fork the repository.
2. Create a feature branch: `git checkout -b feature/your-feature`.
3. Make your changes and test them.
4. Commit: `git commit -m "Add: your feature"`.
5. Push your branch and open a Pull Request.

## License

This project is licensed under the MIT License. See the [LICENSE](LICENSE) file if one is included in the repository.

---

<p align="center">
  Made with care for students who want to build better money habits.
  <br>
  <strong>SpendWise — Track Smart. Spend Better. Save More.</strong>
</p>
