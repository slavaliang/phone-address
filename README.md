# Phone → Address service (FastAPI + Redis)

Микросервис для хранения и управления связками "телефон-адрес".

## Быстрый старт (Docker Compose)

```bash
unzip phone-address-service.zip
cd phone-address-service
docker compose up --build
```

API будет доступен: http://localhost:8000  
Swagger UI: http://localhost:8000/docs

## Эндпоинты

### 1) Просмотр данных
`GET /phones/{phone}`

- 200: `{ "phone": "...", "address": "..." }`
- 404: phone not found

### 2) Создание новой записи
`POST /phones`

Body:
```json
{ "phone": "+79990001122", "address": "SPb, Nevsky 1" }
```

Поведение:
- По умолчанию используется атомарное создание через Redis `SET NX`.
- Если телефон уже существует: `409 Conflict`.
- Если нужно "создать или перезаписать": `POST /phones?overwrite=true`.

Ответы:
- 201 Created: `{ "phone": "...", "address": "..." }`
- 409 Conflict

### 3) Обновление существующей записи
`PUT /phones/{phone}`

Body:
```json
{ "address": "new address" }
```

- 200: `{ "phone": "...", "address": "..." }`
- 404: phone not found

### 4) Удаление (опционально)
`DELETE /phones/{phone}`

- 204 No Content (если удалено)
- 404 phone not found

## Healthcheck
`GET /health`  
Возвращает статус и результат `redis.ping()`.

## Примеры curl

```bash
curl -X POST "http://localhost:8000/phones" \
  -H "Content-Type: application/json" \
  -d '{"phone":"+79990001122","address":"SPb, Nevsky 1"}'

curl "http://localhost:8000/phones/+79990001122"

curl -X PUT "http://localhost:8000/phones/+79990001122" \
  -H "Content-Type: application/json" \
  -d '{"address":"Updated"}'

curl -X DELETE "http://localhost:8000/phones/+79990001122"
```

## Запуск тестов (через docker compose)

1) Поднять сервисы:
```bash
docker compose up --build -d
```

2) Запустить тесты локально:
```bash
python -m venv .venv
# Linux/Mac
source .venv/bin/activate
# Windows (PowerShell)
# .venv\Scripts\Activate.ps1

pip install -r requirements.txt
export REDIS_URL=redis://localhost:6379/15  # Windows: setx REDIS_URL redis://localhost:6379/15
pytest -q
```

> Примечание: тесты используют Redis на localhost, поэтому удобнее держать Redis поднятым через compose.
