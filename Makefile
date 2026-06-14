.PHONY: install run migrate seed test lint

install:
	pip install -r requirements.txt

run:
	python manage.py runserver

run-asgi:
	daphne -b 0.0.0.0 -p 8000 cameradoc.asgi:application

migrate:
	python manage.py makemigrations
	python manage.py migrate

seed:
	python scripts/seed_db.py
	python scripts/seed_medications.py
	python scripts/seed_facilities.py

superuser:
	python manage.py createsuperuser

test:
	pytest tests/ -v --cov=apps --cov-report=html

lint:
	flake8 apps/ core/ ai_models/

celery:
	celery -A cameradoc worker -l info

celery-beat:
	celery -A cameradoc beat -l info

docker-up:
	docker-compose up -d

docker-down:
	docker-compose down

docker-logs:
	docker-compose logs -f web
