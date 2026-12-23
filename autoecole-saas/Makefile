.PHONY: up down logs migrate superuser
up:
	docker compose up --build -d
down:
	docker compose down
logs:
	docker compose logs -f
migrate:
	docker compose exec backend python manage.py migrate
superuser:
	docker compose exec backend python manage.py createsuperuser
