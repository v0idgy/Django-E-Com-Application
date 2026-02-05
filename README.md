# Django E-Commerce (Layered Architecture)


A Django e-commerce app that follows a layered architecture with a service-oriented domain layer, PostgreSQL as the primary datastore, and optional Redis-backed caching/session storage.

## Features
- Product catalog with categories and slugs
- Cart for anonymous and authenticated users
- Checkout flow that creates orders and reserves inventory
- REST API for catalog, cart, and orders
- Django admin for managing data

## Architecture
Client layer
- HTML templates rendered by Django
- Optional REST API consumers

Application layer
- URL routing in `ecommerce/urls.py`
- Views in `store/views.py`
- API views in `store/api_views.py`

Domain layer
- Business rules in `store/services.py`

Data layer
- Models in `store/models.py`
- PostgreSQL configured in `ecommerce/settings.py`

External services
- Payment model is present but not integrated with a real provider

## Tech Stack
- Django 4.2
- Django REST Framework
- PostgreSQL
- Redis (optional, enabled with `REDIS_URL`)
- Gunicorn (included in requirements)

## Project Structure
- `manage.py`
- `ecommerce/` project settings and routing
- `store/` core app with models, services, views, and API
- `templates/` shared templates

## Configuration
The app uses environment variables with sensible defaults:

- `DJANGO_SECRET_KEY` default `dev-only-change-me`
- `DJANGO_DEBUG` default `True`
- `DJANGO_ALLOWED_HOSTS` default `*`
- `POSTGRES_DB` default `ecommerce`
- `POSTGRES_USER` default `postgres`
- `POSTGRES_PASSWORD` default `postgres`
- `POSTGRES_HOST` default `localhost`
- `POSTGRES_PORT` default `5432`
- `REDIS_URL` optional, enables Redis cache and session backend

## Local Setup
1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Ensure PostgreSQL is running and create a database/user that match your env vars.

4. Run migrations and start the server:

```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Then open http://localhost:8000.

## Quick Start
Docker (recommended for local parity):

```bash
docker compose up --build
```

Local (virtualenv):

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

## Docker (Local Dev Stack)
Docker Compose runs PostgreSQL, Redis, and Django with live mounts:

```bash
docker compose up --build
```

Then open http://localhost:8000.

## Screenshots
Add screenshots to `docs/screenshots/` and update the paths below.

![Home](/Users/v0idgy/Documents/Django-E-Com-Application/docs/screenshots/home.png)
![Product Detail](/Users/v0idgy/Documents/Django-E-Com-Application/docs/screenshots/product-detail.png)
![Cart](/Users/v0idgy/Documents/Django-E-Com-Application/docs/screenshots/cart.png)

## Sample Data
The `0002_seed_data` migration inserts sample categories, products, and inventory. It runs automatically on `python manage.py migrate`.

## Routes

Web
- `/` product list
- `/category/<slug>/` category filter
- `/products/<slug>/` product detail
- `/cart/` cart summary
- `/cart/add/<product_id>/` add item (POST)
- `/cart/remove/<product_id>/` remove item (POST)
- `/checkout/` checkout (login required)
- `/checkout/success/<order_id>/` success page
- `/signup/` account creation
- `/accounts/login/` sign in
- `/admin/` admin UI

API
- `/api/categories/`
- `/api/products/`
- `/api/cart/` GET cart, DELETE clear
- `/api/cart/items/` POST add item (`product_id`, `quantity`)
- `/api/cart/items/<item_id>/` DELETE remove, PATCH update (`quantity`)
- `/api/checkout/` POST create order (login required)
- `/api/checkout/guest/` POST create order with `email`
- `/api/orders/` GET list (login required)
- `/api/orders/<id>/` GET detail (login required)

## Notes
- Checkout reserves inventory in `store/services.py`.
- Payment processing is modeled but not integrated.
- Add a task queue (Celery + Redis) for async workflows like emails or payment callbacks.
