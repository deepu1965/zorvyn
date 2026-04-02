# Finance Tracking System

A Python-powered backend for managing and analyzing financial records built with FastAPI, SQLAlchemy, and SQLite.

## Tech Stack

| Component | Technology |
|---|---|
| Framework | FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy |
| Authentication | JWT (python-jose) |
| Password Hashing | passlib + bcrypt |
| Validation | Pydantic |

## Project Structure

```
zorvyn/
├── app/
│   ├── main.py              # App entry point
│   ├── config.py             # Settings
│   ├── database.py           # DB engine and session
│   ├── dependencies.py       # Auth and role guards
│   ├── models/               # SQLAlchemy models
│   │   ├── user.py
│   │   └── transaction.py
│   ├── schemas/              # Pydantic schemas
│   │   ├── user.py
│   │   └── transaction.py
│   ├── routes/               # API endpoints
│   │   ├── auth.py
│   │   ├── users.py
│   │   ├── transactions.py
│   │   └── analytics.py
│   └── services/             # Business logic
│       ├── auth.py
│       ├── user.py
│       ├── transaction.py
│       └── analytics.py
├── seed.py                   # Sample data script
├── requirements.txt
└── README.md
```

## Setup and Installation

```bash
git clone <repository-url>
cd zorvyn

python -m venv venv
source venv/bin/activate      # Linux/Mac
# venv\Scripts\activate       # Windows

pip install -r requirements.txt
```

## Running the App

```bash
uvicorn app.main:app --reload --port 8000
```

The API will be available at `http://localhost:8000`

Interactive API docs: `http://localhost:8000/docs`

## Seed Data

To populate the database with sample users and transactions:

```bash
python seed.py
```

This creates three users:

| Username | Password | Role |
|---|---|---|
| admin | admin123 | admin |
| analyst | analyst123 | analyst |
| viewer | viewer123 | viewer |

Plus 20 sample transactions across various categories.

## API Endpoints

### Authentication
| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/auth/register` | Public | Register a new user |
| POST | `/auth/login` | Public | Login and get JWT token |

### Users
| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | `/users/me` | Any authenticated user | View own profile |
| GET | `/users/` | Admin only | List all users |
| PUT | `/users/{id}/role` | Admin only | Update user role |
| DELETE | `/users/{id}` | Admin only | Delete a user |

### Transactions
| Method | Endpoint | Access | Description |
|---|---|---|---|
| POST | `/transactions/` | Admin | Create a transaction |
| GET | `/transactions/` | Viewer+ | List with optional filters |
| GET | `/transactions/{id}` | Viewer+ | View single transaction |
| PUT | `/transactions/{id}` | Admin | Update a transaction |
| DELETE | `/transactions/{id}` | Admin | Delete a transaction |
| GET | `/transactions/export/csv` | Analyst+ | Download CSV export |
| GET | `/transactions/export/json` | Analyst+ | Download JSON export |
| POST | `/transactions/import/csv` | Admin | Import from CSV file |

### Analytics
| Method | Endpoint | Access | Description |
|---|---|---|---|
| GET | `/analytics/summary` | Viewer+ | Total income, expenses, balance |
| GET | `/analytics/categories` | Analyst+ | Category-wise breakdown |
| GET | `/analytics/monthly` | Analyst+ | Monthly income/expense totals |
| GET | `/analytics/recent` | Viewer+ | Last 10 transactions |

## Filtering and Pagination

The `GET /transactions/` endpoint supports query parameters:

| Parameter | Type | Description |
|---|---|---|
| `category` | string | Filter by category |
| `type` | string | Filter by "income" or "expense" |
| `start_date` | date | Start of date range (YYYY-MM-DD) |
| `end_date` | date | End of date range (YYYY-MM-DD) |
| `page` | int | Page number (default: 1) |
| `per_page` | int | Items per page (default: 20) |

Example: `GET /transactions/?category=salary&type=income&page=1&per_page=10`

## Role-Based Access Control

The system uses a hierarchical role model:

```
viewer < analyst < admin
```

| Feature | Viewer | Analyst | Admin |
|---|---|---|---|
| View transactions | Yes | Yes | Yes |
| View basic summary | Yes | Yes | Yes |
| View recent activity | Yes | Yes | Yes |
| Category breakdown | No | Yes | Yes |
| Monthly analytics | No | Yes | Yes |
| Export CSV/JSON | No | Yes | Yes |
| Create/Update/Delete records | No | No | Yes |
| Manage users | No | No | Yes |
| Import CSV | No | No | Yes |

## Testing the API

1. Start the server and seed data as described above
2. Open `http://localhost:8000/docs` for Swagger UI
3. Click **Authorize** and paste a JWT token obtained from `/auth/login`
4. Try out any endpoint directly from the browser

Example login request:
```json
{
  "username": "admin",
  "password": "admin123"
}
```

## Assumptions

- All monetary amounts are stored as floating point numbers in a single currency
- Transactions are not user-scoped for viewing (any authenticated user can see all transactions), but only admins can create/modify/delete
- The seed script checks for existing data before inserting to avoid duplicates
- SQLite is used for simplicity and portability, no external database setup needed
- JWT tokens expire after 60 minutes by default
- New users register with the "viewer" role by default

## Error Handling

The API returns appropriate HTTP status codes:

| Code | Meaning |
|---|---|
| 200 | Success |
| 201 | Created |
| 400 | Bad request (duplicate user, invalid data) |
| 401 | Unauthorized (missing or invalid token) |
| 403 | Forbidden (insufficient role) |
| 404 | Not found |
| 422 | Validation error (Pydantic) |

## Deployment (Render)

This project is configured for easy deployment on [Render](https://render.com).

1. Push this repository to GitHub.
2. Sign in to Render and go to the Dashboard.
3. Click **New** -> **Blueprint**.
4. Connect your GitHub repository.
5. Render will automatically detect the `render.yaml` file and deploy your API as a Web Service.
6. The `seed.py` script is configured to run on startup to ensure the SQLite database has sample data.

*Note: Since Render's free tier uses ephemeral file systems, SQLite data will reset on new deployments. The environment variables are set up to allow you to easily plug in a managed PostgreSQL `DATABASE_URL` later without code changes.*
