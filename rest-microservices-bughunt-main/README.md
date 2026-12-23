
# REST Microservices Bug Hunt

Навчальний проєкт для пошуку та виправлення помилок у мікросервісній системі REST API.

## Мікросервіси

- auth-service — авторизація користувачів.
- product-service — отримання інформації про товари.
- order-service — створення та перегляд замовлень.

## Технології

- Python
- FastAPI
- HTTPX
- Pytest
- Docker
- Docker Compose

## Запуск проєкту

Встановіть Docker Desktop і запустіть його.

У терміналі в кореневій папці проєкту виконайте:

```bash
docker compose up --build
```

## Адреси сервісів

- Auth: http://localhost:8001/docs
- Products: http://localhost:8002/docs
- Orders: http://localhost:8003/docs

## Мета роботи

Знайти навмисно внесені помилки, написати тести pytest, оцінити критичність помилок та виправити їх у окремих Git-гілках.
