# Metrics API

API REST independiente del ecosistema CMS para registrar eventos de navegación y consultar métricas básicas de sitios web.

## Tecnologías

- Python 3.15.0
- FastAPI y Uvicorn
- SQLAlchemy
- PostgreSQL y psycopg2-binary
- Pydantic
- python-dotenv

## Arquitectura

Se utiliza una arquitectura por capas: **Controller → Service → Repository**.

## Funcionalidades

- Registrar eventos de navegación.
- Consultar eventos registrados por sitio.
- Obtener el total de visitas (`page_view`) y eventos.
- Consultar las páginas más visitadas.

## Instalación

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
```

Configura `DATABASE_URL` en `.env` con las credenciales de tu PostgreSQL y una base de datos existente, por ejemplo `metrics_db`.

```env
DATABASE_URL=postgresql+psycopg2://usuario:contraseña@localhost:5432/metrics_db
```

## Ejecución

```powershell
uvicorn main:app --reload
```

La aplicación crea la tabla `eventos` al iniciar si no existe.

Documentación: `http://localhost:8000/docs`

## Endpoints

Todos utilizan el prefijo `/api/v1`.

| Método | Endpoint | Descripción |
|---|---|---|
| POST | `/events` | Registrar un evento. |
| GET | `/sites/{site_id}/events` | Consultar eventos del sitio. |
| GET | `/sites/{site_id}/metrics` | Consultar resumen de métricas. |
| GET | `/sites/{site_id}/pages` | Consultar páginas más visitadas. |

## Ejemplo de evento

```json
{
  "site_id": "sitio-demo",
  "page_path": "/blog/inicio",
  "event_type": "page_view"
}
```

Para contabilizar visitas, el tipo de evento debe ser `page_view`. Otros tipos se almacenan y cuentan como eventos, pero no incrementan las visitas.

## Alcance y limitaciones

- La API registra los eventos que recibe; todavía no incorpora un script de seguimiento automático en los sitios generados.
- No incluye autenticación ni integración automática con Builder API.
- Las métricas se calculan a partir de los eventos almacenados en PostgreSQL.
- La creación de tablas usa `SQLAlchemy create_all`; no se incluyen migraciones con Alembic.
