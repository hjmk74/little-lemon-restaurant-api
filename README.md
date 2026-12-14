# Little Lemon — Restaurant API

A deployed Django REST Framework API for a Mediterranean restaurant. The project demonstrates menu management, table availability, booking creation, token authentication, role-based permissions, database integration, and automated tests.

## Live Demo

- **API base URL:** https://little-lemon-restaurant-api.vercel.app/
- **Interactive Swagger documentation:** https://little-lemon-restaurant-api.vercel.app/api/docs/
- **OpenAPI schema:** https://little-lemon-restaurant-api.vercel.app/api/schema/
- **Django Admin:** https://little-lemon-restaurant-api.vercel.app/admin/ (administrator access only)

Visitors can open Swagger without an account to inspect the API and try public endpoints. The deployed API uses a persistent TiDB Cloud MySQL database.

## Features

- Menu API: public list/detail; staff-only create, update, and delete.
- Tables API: public table listing and availability filtering.
- Booking API: public booking creation with automatic table assignment and validation; booking records and management are staff-only.
- Registration and token authentication.
- Django Admin for restaurant management.
- Database-enforced prevention of booking the same table at the same date and time.
- Automated Django API tests.
- Interactive OpenAPI documentation with Swagger UI.

## Technology Stack

- Python 3.10
- Django 4.2
- Django REST Framework
- MySQL / TiDB Cloud
- Django REST Framework Token Authentication
- drf-spectacular (OpenAPI / Swagger)
- PyMySQL
- Vercel

## Try the API

1. Open the [Swagger UI](https://little-lemon-restaurant-api.vercel.app/api/docs/).
2. Expand **Menu** and run `GET /api/menu/` to view menu items.
3. Expand **Tables** and run `GET /api/tables/` to view active tables.
4. Try table availability with query parameters `date`, `slot`, and `party_size`.
5. Try `POST /api/bookings/` to create a sample reservation. Use a future date and a slot from 10 to 20.

Example booking body:

```json
{
  "first_name": "Demo Guest",
  "reservation_date": "YYYY-MM-DD",
  "reservation_slot": 14,
  "party_size": 2
}
```

Replace `YYYY-MM-DD` with a future date. The API selects a suitable available active table automatically. Repeating a booking for the same table, date, and slot is rejected.

### Authentication and permissions

- Public visitors can read menu items and active tables.
- Public visitors can create bookings.
- Booking lists/details and restaurant management operations are staff-only.
- Anyone can register an ordinary account through `POST /api/registration/` and obtain a token through `POST /api/token/`.
- An ordinary registered account does **not** receive staff or administrator privileges.
- Swagger's **Authorize** control accepts a token in the format `Token YOUR_AUTH_TOKEN`; it does not grant permissions by itself.

There is no public administrator or staff demo credential. Do not publish the private administrator account, password, API token, database credentials, or Django secret key. A dedicated restricted demo account can be added separately if authenticated visitor testing is needed.

## API Endpoints

| Method | Endpoint | Description | Access |
|---|---|---|---|
| GET | `/api/menu/` | List menu items | Public |
| GET | `/api/menu/{id}/` | Retrieve a menu item | Public |
| POST | `/api/menu/` | Create a menu item | Staff |
| PUT/PATCH/DELETE | `/api/menu/{id}/` | Update or delete a menu item | Staff |
| GET | `/api/tables/` | List active tables | Public |
| GET | `/api/tables/?date=YYYY-MM-DD&slot=14&party_size=2` | Find available tables | Public |
| POST | `/api/tables/` | Create a table | Staff |
| GET | `/api/bookings/` | List bookings | Staff |
| POST | `/api/bookings/` | Create a booking | Public |
| GET | `/api/bookings/{id}/` | Retrieve a booking | Staff |
| PUT/PATCH/DELETE | `/api/bookings/{id}/` | Manage a booking | Staff |
| POST | `/api/registration/` | Register an ordinary user | Public |
| POST | `/api/token/` | Obtain an authentication token | Public |

## Booking Rules

- Choose today or a future date.
- Reservation slots are integers from 10 through 20.
- Party size must be between 1 and 20.
- The API assigns the smallest suitable available active table when no table is specified.
- A selected table must have enough seats.
- A table cannot be double-booked for the same date and reservation slot.

## Run Locally

### Requirements

- Python 3.10
- Pipenv
- MySQL (optional; SQLite is used when `DB_HOST` is empty)

### Setup

```powershell
py -3.10 -m pip install pipenv
py -3.10 -m pipenv install
Copy-Item .env.example .env
```

Configure the values in `.env`. For local SQLite development, leave `DB_HOST` empty. For MySQL, configure `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`, and `DB_PORT`.

Apply migrations and start the server:

```powershell
py -3.10 -m pipenv run python manage.py migrate
py -3.10 -m pipenv run python manage.py runserver
```

Open http://127.0.0.1:8000/.

Optional: create a local administrator:

```powershell
py -3.10 -m pipenv run python manage.py createsuperuser
```

## Automated Tests

Run the restaurant test suite:

```powershell
py -3.10 -m pipenv run python manage.py test restaurant
```

The tests cover the home page, public Swagger/schema access, menu reads and staff CRUD, table listing and availability, booking creation and validation, automatic table assignment, duplicate prevention, registration, token login, and access-control behavior.

GitHub Actions runs the test suite automatically on pushes and pull requests to `main`. See the **Actions** tab in this repository for the latest run.

## Deployment and Configuration

The production application is deployed on Vercel and connects to TiDB Cloud MySQL through environment variables. Keep all secrets in the hosting provider's environment-variable settings; never commit `.env`, database passwords, private tokens, or `DJANGO_SECRET_KEY`.

## Project Purpose

Built as a backend portfolio project to demonstrate practical Django and REST API development, relational database design, authentication, authorization, validation, API documentation, deployment, and automated testing.
