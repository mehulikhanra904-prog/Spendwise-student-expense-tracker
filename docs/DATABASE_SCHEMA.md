# SpendWise – Database Schema

SpendWise uses **SQLite** (`backend/spendwise.db`) managed with **SQLAlchemy 2.0**. Foreign-key constraints are enforced on every connection via `PRAGMA foreign_keys=ON`.

## Entity Relationship Summary

- One **User** can have many **Expenses** (`1 : N`, `ON DELETE CASCADE`)
- One **User** can have many **Budgets** (`1 : N`, `ON DELETE CASCADE`, unique per `(user_id, month, year)`)

---

## Tables

### 1. `users`
Stores registered student accounts.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `INTEGER` | Primary Key, Indexed | Unique user ID |
| `name` | `VARCHAR(100)` | `NOT NULL` | Student's full name |
| `email` | `VARCHAR(150)` | `NOT NULL`, `UNIQUE`, Indexed | Normalized lowercase email |
| `hashed_password` | `VARCHAR(255)` | `NOT NULL` | Salted `bcrypt` password hash |
| `created_at` | `DATETIME` | `NOT NULL` | UTC creation timestamp |

---

### 2. `expenses`
Stores individual expense transactions owned by a user.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `INTEGER` | Primary Key, Indexed | Unique expense ID |
| `user_id` | `INTEGER` | `NOT NULL`, FK → `users.id` (`ON DELETE CASCADE`), Indexed | Owner user ID |
| `title` | `VARCHAR(120)` | `NOT NULL` | Expense title (e.g., `Mess Lunch`) |
| `amount` | `NUMERIC(12, 2)` | `NOT NULL`, `CHECK (amount > 0)` | Amount in INR (`₹`) |
| `category` | `VARCHAR(50)` | `NOT NULL`, Indexed | Predefined student category |
| `description` | `TEXT` | Nullable, default `""` | Optional note |
| `expense_date` | `DATE` | `NOT NULL`, Indexed | Date of expense (`YYYY-MM-DD`) |
| `created_at` | `DATETIME` | `NOT NULL` | UTC creation timestamp |

Allowed categories:
`Food & Mess`, `Hostel & Rent`, `Transport`, `Books & Academics`, `Subscriptions`, `Entertainment`, `Shopping`, `Health`, `Miscellaneous`.

---

### 3. `budgets`
Stores monthly spending limits per user.

| Column | Type | Constraints | Description |
|---|---|---|---|
| `id` | `INTEGER` | Primary Key, Indexed | Unique budget ID |
| `user_id` | `INTEGER` | `NOT NULL`, FK → `users.id` (`ON DELETE CASCADE`), Indexed | Owner user ID |
| `monthly_limit` | `NUMERIC(12, 2)` | `NOT NULL`, `CHECK (monthly_limit > 0)` | Monthly budget in INR (`₹`) |
| `month` | `INTEGER` | `NOT NULL`, `CHECK (month >= 1 AND month <= 12)` | Calendar month (`1–12`) |
| `year` | `INTEGER` | `NOT NULL`, `CHECK (year >= 2000 AND year <= 2100)` | Calendar year |
| `created_at` | `DATETIME` | `NOT NULL` | UTC creation timestamp |

Table-level unique constraint: `uq_budgets_user_month_year (user_id, month, year)`.
