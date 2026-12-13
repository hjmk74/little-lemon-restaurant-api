# Little Lemon - Django Restaurant API

## Project Overview

Little Lemon is a Django application for a Mediterranean restaurant. It serves a restaurant home page and provides REST API endpoints for menu items, table bookings, user registration, and token authentication.

The project uses MySQL when database environment variables are configured. SQLite is used as a local fallback when `DB_HOST` is not set.

## Requirements

- Python 3.10
- MySQL 8.x (for the MySQL configuration)
- Pipenv

## Technology Stack

- Python 3.10
- Django
- Django REST Framework
- MySQL
- Django REST Framework Token Authentication
- Pipenv

## Features

- Restaurant home page with menu highlights
- Menu API with list, detail, create, update, and delete operations
- Table management API with unique table numbers, seating capacity, and active status
- Booking API with automatic table assignment, party-size validation, table-specific availability, and database-enforced double-booking prevention
- Public account registration and token login
- Role-aware API access: public menu reads, staff-only menu changes, public booking creation, and staff-only booking management
- Django administration interface
- Automated API tests

## Setup on Windows

### 1. Open the project

Extract or clone the repository, then open the project folder containing `manage.py` in VS Code.

### 2. Install Pipenv and project dependencies

```powershell
py -3.10 -m pip install pipenv
py -3.10 -m pipenv install
```

### 3. Configure the database

For MySQL, create the database:

```sql
CREATE DATABASE littlelemon CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

Copy `.env.example` to `.env` and enter your local Django and database settings. Set `DB_HOST=127.0.0.1` to use MySQL. Leave `DB_HOST` empty to use SQLite for local development.

Never commit your real `.env` file or share database passwords and secret keys.

### 4. Run database migrations

```powershell
py -3.10 -m pipenv run python manage.py migrate
```

### 5. Create an administrator (optional)

```powershell
py -3.10 -m pipenv run python manage.py createsuperuser
```

### 6. Start the development server

```powershell
py -3.10 -m pipenv run python manage.py runserver
```

Open the application at:

http://127.0.0.1:8000/

## Interactive API Documentation

The public Swagger UI is available at:

- `/api/docs/` — interactive API explorer with request and response schemas.
- `/api/schema/` — raw OpenAPI 3 schema (JSON/YAML depending on the Accept header).

Open `https://YOUR-DEPLOYED-DOMAIN/api/docs/` after deployment. Swagger UI lets visitors inspect endpoints and try requests against the deployed API without downloading the source code.

### Trying protected endpoints

Public endpoints can be tried without signing in. To try staff-only operations:

1. Register an account with `POST /api/registration/`.
2. Grant that account staff access using Django Admin (only an existing administrator can do this).
3. Sign in with `POST /api/token/` using the staff account's username and password.
4. In Swagger UI, select **Authorize** and enter the token using this exact format: `Token YOUR_AUTH_TOKEN`.

The schema and Swagger UI are public, but they do not grant access to protected data or actions. Booking records and management operations remain staff-only. Public booking creation is still validated by the API. Never place real passwords, tokens, secret keys, or private booking data in screenshots or public examples.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/menu/` | List menu items |
| POST | `/api/menu/` | Create a menu item |
| GET | `/api/menu/{id}/` | Retrieve a menu item |
| PUT | `/api/menu/{id}/` | Replace a menu item |
| PATCH | `/api/menu/{id}/` | Partially update a menu item |
| DELETE | `/api/menu/{id}/` | Delete a menu item |
| GET | `/api/tables/` | List active tables and seating capacity |
| GET | `/api/tables/?date=2026-12-20&slot=14&party_size=3` | Find tables available for a date, time, and group size |
| GET | `/api/tables/{id}/` | Retrieve a table |
| POST | `/api/tables/` | Create a table (staff only) |
| GET | `/api/bookings/` | List bookings |
| POST | `/api/bookings/` | Create a booking |
| GET | `/api/bookings/{id}/` | Retrieve a booking |
| PUT/PATCH | `/api/bookings/{id}/` | Update a booking |
| DELETE | `/api/bookings/{id}/` | Delete a booking |
| POST | `/api/registration/` | Register a user |
| POST | `/api/token/` | Obtain an authentication token |

## Example Booking Request

```http
POST /api/bookings/
Content-Type: application/json
```

```json
{
  "first_name": "Alex Morgan",
  "reservation_date": "2026-12-20",
  "reservation_slot": 14,
  "party_size": 3
}
```

Use a current or future date and a reservation slot between 10 and 20. party_size defaults to 2 and must be between 1 and 20. The API automatically assigns the smallest suitable available active table. To request a specific table, include its table ID; the API checks both availability and seating capacity. The response includes the assigned table ID and table number.

## Access Rules

| Resource | Public access | Staff access |
|---|---|---|
| Menu | List and retrieve | Create, update, and delete |
| Tables | List and retrieve active tables | Create, update, and delete |
| Bookings | Create a booking | List, retrieve, update, and delete |

Staff access uses Django's `is_staff` flag. Create a staff account with `createsuperuser` or grant staff access through the Django admin.

## Authentication

Register an account using `POST /api/registration/` with a username, email, and password.

Send the username and password to `POST /api/token/` to obtain an authentication token.

For staff-only API operations, include this HTTP header:

```http
Authorization: Token YOUR_AUTH_TOKEN
```

## Django Admin

Menu items and bookings can also be managed through the Django administration interface at:

http://127.0.0.1:8000/admin/

Create an administrator account using the `createsuperuser` command described above.

## Running Tests

Run the restaurant application test suite:

```powershell
py -3.10 -m pipenv run python manage.py test restaurant
```

The test suite covers the home page, menu CRUD, table listing, automatic table assignment, table availability, seating-capacity validation, booking validation, registration, token login, and access-control rules. Run it locally after installing dependencies and applying migrations.

## Deployment Notes

The repository is prepared for environment-based configuration, but no public API deployment is currently configured. Before deploying, set a strong `DJANGO_SECRET_KEY`, set `DJANGO_DEBUG=False`, configure `DJANGO_ALLOWED_HOSTS`, and provision a persistent database. Token authentication must be served over HTTPS.

## Project Purpose

This project was developed as part of the Meta Back-End Developer Professional Certificate capstone work. It demonstrates Django application development, REST API implementation, database integration, user registration, token authentication, and automated testing.
