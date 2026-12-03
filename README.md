# Metrics API (`Metrics-API`)

API independiente para recepción pública de eventos de navegación desde sitios generados y consulta administrativa protegida de métricas por sitio.

## Tecnologías

- Python 3.11+ / FastAPI / Uvicorn
- SQLAlchemy 2.0 + PostgreSQL (`psycopg2-binary`)
- Pydantic v2 + `python-dotenv`
- Pruebas: `pytest`

## Estructura del proyecto

- `main.py`: aplicación FastAPI, CORS para ingesta pública y lifespan.
- `config.py`: configuración de base de datos, `METRICS_ADMIN_API_KEY`, `ALLOWED_ORIGINS` y `RATE_LIMIT_PER_MINUTE`.
- `seguridad.py`: verificación de `X-API-Key` administrativa, validación de `Origin`/`Referer` y limitador de tasa por IP (ventana deslizante de 60s).
- `models/evento.py` y `models/schemas.py`.
- `repositories/evento_repository.py`.
- `services/metricas_service.py`.
- `controllers/metricas_controller.py`.
- `tests/test_metrics_api.py`.

## Instalación y ejecución local (puerto `8002`)

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
uvicorn main:app --host 0.0.0.0 --port 8002 --reload
```

## Variables de entorno (`.env.example`)

- `DATABASE_URL`: `postgresql+psycopg2://postgres:postgres@localhost:5432/metrics_db`
- `METRICS_ADMIN_API_KEY`: clave obligatoria (`X-API-Key`) para consultar métricas y eventos.
- `ALLOWED_ORIGINS`: orígenes permitidos en `POST /api/v1/events` y CORS (separados por coma, o `*` en desarrollo).
- `RATE_LIMIT_PER_MINUTE`: máximo de eventos por minuto por IP (por defecto `120`).

## Endpoints

- `POST /api/v1/events` (**público**): registra `{ "site_id", "page_path", "event_type" }`. Valida formato (`page_path` inicia con `/`, sin `..`; `event_type` `^[a-z0-9_]{1,50}$`), origen y rate limit (`429`).
- `GET /api/v1/sites/{site_id}/metrics` (**protegido con `X-API-Key`**): devuelve `total_visitas` (`page_view`) y `total_eventos`.
- `GET /api/v1/sites/{site_id}/pages` (**protegido con `X-API-Key`**): páginas más visitadas (`page_path`, `visitas`).
- `GET /api/v1/sites/{site_id}/events` (**protegido con `X-API-Key`**): últimos eventos registrados (máx. 500).
- `GET /api/health`: estado del servicio.

## Pruebas

```bash
pytest tests/test_metrics_api.py -v
```