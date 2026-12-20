<p align="center">
  <img src="docs/images/cover.svg" alt="Train Station API — train and route illustration" width="100%">
</p>

<p align="center">
  <strong>A REST API for railway schedules and seat reservations.</strong><br>
  Built with Django REST Framework, PostgreSQL and Docker.
</p>

<p align="center">
  <a href="#features">Features</a> ·
  <a href="#getting-started">Getting started</a> ·
  <a href="#api-reference">API reference</a> ·
  <a href="#booking-a-ticket">Booking a ticket</a> ·
  <a href="#data-model">Data model</a>
</p>

## Overview

Train Station API brings stations, routes, trains, crews and journeys together in one service. Registered passengers can find journeys and reserve seats. Staff users can manage railway resources.

## Features

- **Journey search** — filter departures by source, destination and date.
- **Seat availability** — see remaining tickets in journey listings and occupied seats in journey details.
- **Reservations** — create an order with one or more tickets, with seat and carriage validation.
- **Account management** — register, obtain JWT tokens and manage your profile.
- **Railway management** — staff can create and update stations, routes, train types, trains, crews and journeys.
- **Interactive documentation** — explore the OpenAPI schema through Swagger UI.

## Getting started

### Docker Compose

Requirements — Docker and Docker Compose.

```bash
git clone https://github.com/brit2pac/train-station-api.git
cd train-station-api
cp '.env.sample  ' .env
docker compose up --build
```

The sample environment filename has two trailing spaces. The command above preserves them. Compose starts PostgreSQL and applies Django migrations before launching the API.

Open [Swagger UI](http://localhost:8000/api/docs/) or the [Browsable API](http://localhost:8000/api/station/). Railway resources require an authenticated user.

To create a staff account for managing railway data, run

```bash
docker compose exec web python manage.py createsuperuser
```

Use the Django admin at [http://localhost:8000/admin/](http://localhost:8000/admin/) or the staff account with the token endpoint.

### Local Python

For a SQLite-based local run without Docker, use Python 3.13.

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Without `POSTGRES_HOST`, Django uses SQLite. The API is available at [http://127.0.0.1:8000/api/docs/](http://127.0.0.1:8000/api/docs/).

## API reference

All paths below are relative to `http://localhost:8000`.

| Resource | Endpoint | Purpose |
| --- | --- | --- |
| Registration | `POST /api/user/register/` | Create a passenger account |
| Token | `POST /api/user/token/` | Obtain access and refresh tokens |
| Refresh | `POST /api/user/token/refresh/` | Refresh an access token |
| Profile | `GET, PATCH /api/user/me/` | Read or update your profile |
| Stations | `/api/station/stations/` | Station coordinates and names |
| Routes | `/api/station/routes/` | Source, destination and distance |
| Train types | `/api/station/train-types/` | Train categories |
| Trains | `/api/station/trains/` | Train and carriage capacity |
| Crews | `/api/station/crews/` | Crew members |
| Journeys | `/api/station/journeys/` | Timetables and seat availability |
| Orders | `/api/station/orders/` | Create and view your orders |
| OpenAPI | `/api/schema/` | Machine-readable API schema |
| Swagger | `/api/docs/` | Interactive API documentation |

### Explore a journey

Search parameters can be combined. Station names support partial, case-insensitive matching.

```text
GET /api/station/journeys/?source=Kyiv&destination=Lviv&date=2026-12-21
```

Use `GET /api/station/journeys/{id}/` for the route, train, crew and taken places. Dates use `YYYY-MM-DD`. List responses are paginated.

## Booking a ticket

1. Register with `POST /api/user/register/` using `username`, `email` and `password`.
2. Send `username` and `password` to `POST /api/user/token/`.
3. Include the returned access token in the `Authorization: Bearer <access_token>` header.
4. Find a journey and inspect its details to choose an available carriage and seat.
5. Send `POST /api/station/orders/` with a ticket list.

Example request body, using an existing journey ID

```json
{
  "tickets": [
    {"journey": 1, "cargo": 1, "seat": 12},
    {"journey": 1, "cargo": 1, "seat": 13}
  ]
}
```

A passenger can list their orders with `GET /api/station/orders/`. To populate a fresh database, use a staff account to create a train type, train, stations, route and journey before booking.

## Data model

<p align="center">
  <img src="docs/images/data-model.svg" alt="Entity relationship diagram for stations, routes, trains, journeys, crews, orders and tickets" width="100%">
</p>

The editable diagram is available in [draw.io format](docs/data-model.drawio). The diagram summarizes the Django models and their relationships, including the many-to-many crew assignment.

## API screenshots

### Swagger overview

![Train Station API Swagger overview](docs/images/swagger-overview.png)

### Journey search parameters

![Journey search parameters in Swagger](docs/images/swagger-journeys.png)

### Order request example

![Example ticket order request in Swagger](docs/images/swagger-order.png)

The order image shows an example request body. It was not submitted. See the [screenshot guide](docs/screenshots.md) for adding authenticated response screenshots.

## Tests

```bash
python manage.py test
```

With Docker Compose

```bash
docker compose exec web python manage.py test
```
