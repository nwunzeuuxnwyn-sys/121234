# KeyEstate MVP (FastAPI + SQLAlchemy + PostgreSQL + Redis/Celery)

MVP платформы аренды с передачей ключей (MEET/REMOTE) и интеграцией умных замков.

## Стек
- **Backend:** FastAPI, SQLAlchemy, Alembic
- **DB:** PostgreSQL
- **Очереди/фон:** Redis + Celery
- **Auth:** JWT access/refresh
- **Docs:** Swagger/OpenAPI (`/docs`)

## Запуск

```bash
cp .env.example .env
# сгенерируйте ENCRYPTION_KEY (32-byte key, base64url)
python - <<'PY'
import base64, os
print(base64.urlsafe_b64encode(os.urandom(32)).decode())
PY

pip install -r requirements.txt
docker compose up -d
alembic upgrade head
uvicorn app.main:app --reload
```

В отдельном терминале для воркера:

```bash
celery -A app.workers.celery_app.celery_app worker -Q lock-codes -l info
```

## Структура

```text
app/
  api/              # Роуты: auth, listings, locks, bookings
  core/             # Config, JWT, deps, AES-GCM
  db/               # Base, session
  models/           # SQLAlchemy модели
  providers/        # LockProvider + GenericLockProvider(mock)
  schemas/          # Pydantic схемы
  services/         # Бизнес-логика
  workers/          # Celery app + tasks
alembic/
  versions/         # миграции
```

## Реализованные функции
1. Регистрация/логин с ролями `GUEST/HOST/ADMIN`.
2. HOST: создание/редактирование/публикация listing + фото.
3. `key_mode`: `MEET` (обязателен `meet_instructions`) и `REMOTE` (lock integration).
4. Guest search по городу (+параметры дат в API), просмотр карточки, создание booking.
5. Booking статусы: `PENDING/CONFIRMED/CANCELLED/COMPLETED`; запрет пересечения confirmed.
6. HOST подтверждает booking; для `REMOTE` + активной интеграции создается фоновая задача генерации access code.
7. Абстракция провайдеров замка через `LockProvider`; реализован `GenericLockProvider`.
8. Endpoint'ы: auth/listings/locks/search/bookings/host decision/access code.
9. Безопасность: RBAC, шифрование credentials через AES-GCM, токены не логируются.

## API endpoints (основные)
- `POST /auth/register`
- `POST /auth/login`
- `POST /auth/refresh`
- `POST /listings` (HOST/ADMIN)
- `PATCH /listings/{listing_id}` (HOST/ADMIN)
- `GET /listings/search?city=...&start_date=...&end_date=...`
- `GET /listings/{listing_id}`
- `POST /locks/validate`
- `GET /locks/list?provider=GENERIC&credentials=...`
- `POST /locks/connect/{listing_id}` (HOST/ADMIN)
- `POST /bookings`
- `POST /host/bookings/{booking_id}/decision` (HOST/ADMIN)
- `GET /bookings/{booking_id}/access-code`

## Примеры запросов

### Регистрация HOST
```bash
curl -X POST http://localhost:8000/auth/register \
  -H 'Content-Type: application/json' \
  -d '{"email":"host@test.com","full_name":"Host","password":"secret123","role":"HOST"}'
```

### Логин
```bash
curl -X POST http://localhost:8000/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"email":"host@test.com","password":"secret123"}'
```

### Создание listing (HOST)
```bash
curl -X POST http://localhost:8000/listings \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H 'Content-Type: application/json' \
  -d '{
    "title":"Loft in center",
    "description":"Nice place",
    "city":"Moscow",
    "address":"Tverskaya 1",
    "price_per_night":5000,
    "key_mode":"REMOTE",
    "check_in_time":"14:00:00",
    "check_out_time":"11:00:00",
    "photo_urls":["https://picsum.photos/400/300"]
  }'
```

### Подключение замка
```bash
curl -X POST http://localhost:8000/locks/connect/1 \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H 'Content-Type: application/json' \
  -d '{"provider":"GENERIC","credentials":"demo-cred-123","lock_external_id":"lock-001"}'
```

### Создание booking (GUEST)
```bash
curl -X POST http://localhost:8000/bookings \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H 'Content-Type: application/json' \
  -d '{"listing_id":1,"start_date":"2026-10-10","end_date":"2026-10-12"}'
```

### Подтверждение booking HOST'ом
```bash
curl -X POST http://localhost:8000/host/bookings/1/decision \
  -H "Authorization: Bearer <ACCESS_TOKEN>" \
  -H 'Content-Type: application/json' \
  -d '{"approve":true}'
```

