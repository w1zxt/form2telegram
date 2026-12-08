# form2telegram

Небольшой FastAPI backend для приёма заявок с сайта и отправки уведомлений в Telegram. Токен бота и chat ID берутся только из переменных окружения.

## Возможности
- POST /submit с проверкой полей и ограничением частоты запросов по IP.
- GET /health для проверки доступности.
- Секреты не возвращаются клиенту и не записываются в логи.
- Telegram API вызывается с таймаутом; ошибки провайдера не раскрывают токен.

## Запуск
Требуется Python 3.10+.

~~~bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
~~~

Заполни BOT_TOKEN и CHAT_ID в окружении, затем запусти:

~~~bash
export BOT_TOKEN="123456:replace-me"
export CHAT_ID="123456789"
uvicorn app.main:app --reload
~~~

Отправка тестовой заявки:

~~~bash
curl -X POST http://127.0.0.1:8000/submit \
  -H "Content-Type: application/json" \
  -d '{"name":"Alex","email":"alex@example.com","message":"Нужен сайт"}'
~~~

## Тесты
~~~bash
pip install pytest
pytest
~~~

Перед публичным запуском добавь HTTPS, настрой CORS под свой домен и вынеси rate limit в Redis или API gateway. Не публикуй .env.

---

# English

A small FastAPI backend that accepts website form submissions and sends notifications to Telegram. Bot credentials are read from environment variables only.

## Features
- POST /submit with input validation and per-IP rate limiting.
- GET /health health check.
- Secrets are never returned to clients or written to application logs.
- Telegram requests use a timeout and return generic provider errors.

## Run
Requires Python 3.10+.

~~~bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
export BOT_TOKEN="123456:replace-me"
export CHAT_ID="123456789"
uvicorn app.main:app --reload
~~~

Send a test submission to POST http://127.0.0.1:8000/submit with JSON fields name, email and message.

## Tests
~~~bash
pytest
~~~

For production, add HTTPS, restrict CORS to your domain, and move rate limiting to Redis or an API gateway. Never commit your .env file.