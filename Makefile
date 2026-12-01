up:
	docker compose up --build -d

down:
	docker compose down

test-notification:
	cd services/notification-service && \
	uv run pytest -n auto --cov=src/notification_service --cov-report=term-missing --cov-report=html:htmlcov
