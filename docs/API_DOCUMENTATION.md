# SpendWise – REST API Documentation

**Base URL (Local):** `http://127.0.0.1:8000`  
**Interactive Docs (Swagger UI):** `http://127.0.0.1:8000/docs`  
**ReDoc:** `http://127.0.0.1:8000/redoc`

All protected endpoints require the HTTP header:
```http
Authorization: Bearer <access_token>
```

---

## 1. Health

### `GET /api`
Returns basic API metadata and status.

### `GET /api/health`
Verifies server status, live SQLite connection (`SELECT 1`), and whether `JWT_SECRET_KEY` is configured.

---

## 2. Authentication (`/api/auth`)

### `POST /api/auth/register`
Creates a new student account and returns a JWT.
- **Body:** `{ "name": "Aarav Sharma", "email": "aarav@college.edu", "password": "Password123" }`
- **Validation:** Password must be 8–72 characters with at least one letter and one number.
- **Responses:** `201 Created` (`TokenResponse`), `409 Conflict` (email already exists), `422 Unprocessable Entity`.

### `POST /api/auth/login`
Authenticates an existing user.
- **Body:** `{ "email": "aarav@college.edu", "password": "Password123" }`
- **Responses:** `200 OK` (`TokenResponse`), `401 Unauthorized`.

### `GET /api/auth/me` *(Protected)*
Returns the currently authenticated user's profile (`id`, `name`, `email`, `created_at`).

---

## 3. Expenses (`/api/expenses`) *(All Protected)*

### `POST /api/expenses`
Creates a new expense for the authenticated user.
- **Body:**
  ```json
  {
    "title": "Mess Lunch",
    "amount": 120.50,
    "category": "Food & Mess",
    "description": "Afternoon thali",
    "expense_date": "2026-12-29"
  }
  ```
- **Responses:** `201 Created`, `422 Unprocessable Entity`.

### `GET /api/expenses`
Lists the authenticated user's expenses with optional query parameters:
- `search` — Case-insensitive match on `title` or `description`
- `category` — Exact category filter
- `start_date`, `end_date` — Inclusive `YYYY-MM-DD` bounds
- `sort_by` — `date_desc` (default), `date_asc`, `amount_desc`, `amount_asc`
- `limit` — Maximum number of rows (`1–1000`)

### `GET /api/expenses/{expense_id}`
Fetches a single expense owned by the authenticated user (`200 OK` or `404 Not Found`).

### `PUT /api/expenses/{expense_id}`
Updates an existing expense owned by the authenticated user (`200 OK` or `404 Not Found`).

### `DELETE /api/expenses/{expense_id}`
Deletes an expense owned by the authenticated user (`204 No Content` or `404 Not Found`).

---

## 4. Budget (`/api/budget`) *(All Protected)*

### `POST /api/budget`
Creates a monthly budget limit (`201 Created`, `409 Conflict` if that month/year already has a budget).
- **Body:** `{ "monthly_limit": 8000, "month": 12, "year": 2026 }`

### `GET /api/budget`
Returns the selected month's budget status (`?month=12&year=2026`, defaults to current month/year) plus all saved budgets.
- Includes `total_spent`, `remaining_balance`, `utilization_percent`, `warning_level` (`safe`, `warning` at `>= 80%`, `exceeded` at `>= 100%`), and `warning_message`.

### `PUT /api/budget/{budget_id}`
Updates `monthly_limit` for a budget owned by the authenticated user (`200 OK` or `404 Not Found`).

---

## 5. Analytics & Reports *(All Protected)*

### `GET /api/analytics/monthly?year=2026`
Returns 12-month spending totals (`label`, `total`, `count`, `year_total`, `has_data`) for the bar chart.

### `GET /api/analytics/category?month=12&year=2026`
Returns category totals and percentages sorted from highest to lowest for the doughnut chart.

### `GET /api/analytics/summary?month=12&year=2026`
Returns dashboard KPIs: `total_monthly_expenses`, `monthly_budget`, `remaining_monthly_budget`, `utilization_percent`, `warning_level`, `warning_message`, `transaction_count`, `highest_spending_category`, and `highest_spending_amount`.

### `GET /api/reports/export-csv`
Streams a downloadable UTF-8 CSV file (`Content-Disposition: attachment`) of the authenticated user's expenses. Supports optional `category`, `start_date`, and `end_date` query parameters.
