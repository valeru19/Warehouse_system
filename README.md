# Xenia WMS — система управления складом

[![CI](https://github.com/valeru19/Warehouse_system/actions/workflows/ci.yml/badge.svg)](https://github.com/valeru19/Warehouse_system/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![React](https://img.shields.io/badge/React-18-61DAFB?logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-5.7-3178C6?logo=typescript&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15-4169E1?logo=postgresql&logoColor=white)

Полнофункциональное приложение складского учёта: асинхронный REST API на **FastAPI** и SPA на **React + TypeScript**.
Справочники, заказы поставщикам, приёмка, отгрузки, остатки с журналом движений и отчёты — в одном проекте, от схемы БД и миграций до интерфейса.

## Возможности

- **Справочники:** категории, товары (SKU, порог контроля запаса `min_stock`), склады, поставщики.
- **Заказы поставщикам:** `draft → sent → received / cancelled`; приёмка обновляет остатки и пишет запись в журнал `stock_log`.
- **Отгрузки:** `draft → confirmed → shipped / cancelled`; списание остатков при отгрузке, повторная отгрузка и нехватка товара отклоняются (`409 Conflict`).
- **Отчёты:** сводка остатков по складам, оповещения о низком запасе, постраничный журнал движений; экспорт отчёта в PDF.
- **Доступ:** JWT-аутентификация и три роли — `admin`, `manager`, `viewer`.
- **Бизнес-правила на сервере:** клиент не присылает агрегаты, все суммы и остатки вычисляются из учётных данных ([политика](app/domain/wms_governance.py)).

## Архитектура

```mermaid
flowchart LR
    UI["React SPA<br/>Vite · TanStack Router / Query"] -->|"REST + JWT"| API

    subgraph Backend["FastAPI (async)"]
        API["Routers<br/>/api/*"] --> SVC["Services<br/>бизнес-логика"]
        SVC --> REPO["Repositories<br/>SQLAlchemy 2"]
    end

    REPO --> DB[("PostgreSQL 15")]
    API -. "rate limit" .-> REDIS[("Redis 7")]
    MIG["Alembic<br/>миграции"] --> DB
```

Слои разделены намеренно: роутеры не знают про SQL, сервисы не знают про HTTP, зависимости собираются через DI-контейнер **Dishka**.
Подробный разбор пути запроса по слоям — в [docs/PIPELINE.md](docs/PIPELINE.md).

## Технологии

| Область | Стек |
| --- | --- |
| Backend | Python 3.11+, FastAPI, SQLAlchemy 2 (async / asyncpg), Alembic, Pydantic v2, Dishka (DI) |
| Безопасность | JWT (python-jose), bcrypt (passlib), роли доступа, rate limit через Redis (fastapi-limiter) |
| Frontend | React 18, TypeScript, Vite, TanStack Router и Query, Zustand, React Hook Form + Zod, Tailwind CSS, Radix UI |
| Данные и инфраструктура | PostgreSQL 15, Redis 7, Docker Compose |
| Качество | pytest + pytest-asyncio, Vitest + Testing Library, ruff, GitHub Actions |

## Быстрый старт в Docker

```bash
cp .env.example .env
docker compose up --build        # db + redis + backend (миграции применяются автоматически) + frontend
docker compose exec backend python scripts/seed_demo_data.py   # демо-данные
```

- Интерфейс: <http://localhost:5173>
- Swagger UI: <http://localhost:8000/docs>

## Тесты и проверки

```bash
poetry install --no-root
poetry run pytest                   # backend: unit-тесты и smoke-проверка приложения (без БД)
ruff check app tests                # линтер (устанавливается отдельно: pipx install ruff)

cd frontend && npm ci
npm run build                       # tsc --noEmit + vite build
npm test                            # Vitest
```

Те же проверки выполняются в [GitHub Actions](.github/workflows/ci.yml) на каждый push и pull request.

## Документация

| Документ | Что внутри |
| --- | --- |
| [docs/PIPELINE.md](docs/PIPELINE.md) | Запуск, маршрут HTTP-запроса по слоям, миграции, Docker |
| [docs/Xenia_WMS_Uml_diagrams.md](docs/Xenia_WMS_Uml_diagrams.md) | UML и C4-диаграммы (Mermaid отображается прямо на GitHub) |
| [docs/xenia_wms.dbml](docs/xenia_wms.dbml) | Физическая схема БД для [dbdiagram.io](https://dbdiagram.io) |
| [docs/Kursovaya_Xenia_WMS.md](docs/Kursovaya_Xenia_WMS.md) | Пояснительная записка: требования, проектирование, тестирование |

---

## Подробности для разработчика

Сборка через **Poetry**, DI через **Dishka**, ORM — **SQLAlchemy 2 (async/asyncpg)**.

## Быстрый старт (локально)

1. `.env.example` скопировать в `.env`, при необходимости поправить `DATABASE_URL`.
2. Поднять PostgreSQL (`docker compose up db` достаточно для БД).
3. Применить миграции: `poetry run alembic upgrade head` (см. блок «Схема БД и миграции» ниже).
4. API: `poetry run uvicorn app.main:app --reload` (при ошибках импорта `app` — `PYTHONPATH=.` перед командой.)

Swagger: `/docs`.

## Схема БД и миграции (Alembic)

- **ORM-модели** в `app/models/*` (на базе `app.core.orm_base.Base`) — **источник схемы** таблиц в PostgreSQL.
- **Новые миграции** генерируются из ORM после правок моделей (БД должна быть доступна по `DATABASE_URL` для сравнения; в `alembic/env.py` DSN переводится в синхронный `psycopg2`):

  ```bash
  poetry run alembic revision --autogenerate -m "кратко что изменилось"
  ```

  Обязательно просмотрите и при необходимости отредактируйте файл в `alembic/versions/` (ENUM в PostgreSQL, триггеры, переименования и т.д.).

- **Применение** миграций к текущей БД:

  ```bash
  poetry run alembic upgrade head
  ```

## Слои приложения

- **`app/models/`** — ORM (источник схемы БД), без Pydantic.
- **`app/api/dto/`** — Pydantic DTO на сущность (запрос/ответ, OpenAPI).
- **`app/api/services/`** — бизнес-логика: оркестрация репозиториев + DTO, **без** FastAPI (в т.ч. `HealthService` для Dishka).
- **`app/api/routers/`** — модули маршрутов; общий префикс — `/api`.
- **Rate limit**: при **`REDIS_URL`** подключён **fastapi-limiter** + Redis (`docker-compose` поднимает `redis`). Без переменной — лимита нет (удобно для локальной отладки).

Фоновые задачи см. **`app/worker/README.md`** (Taskiq / ARQ и др., без самописных циклов).

## Docker

`docker compose up --build` — `db`, `redis`, `backend`. При старте образа **`backend`** автоматически выполняется `alembic upgrade head`, затем uvicorn.

Вручную применить только миграции (без пересборки):  
`docker compose run --rm backend sh -lc "alembic upgrade head"`  
(внутри образа уже `WORKDIR /app`, `PYTHONPATH=/app`.)
