# CMS Metrics API

Servicio independiente encargado de recibir, almacenar y consultar eventos de navegación de los proyectos administrados por el CMS.

Permite obtener información estadística de la landing page y el blog, como visitas totales, páginas más visitadas y evolución de visitas.

Forma parte de una arquitectura modular compuesta por tres APIs independientes:

- **CMS Core API:** administra el contenido y consulta las estadísticas.
- **Builder API:** genera y publica los archivos HTML.
- **Metrics API:** registra y procesa los eventos de navegación.

## Tecnologías

- Python 3.11+
- FastAPI
- Uvicorn
- SQLAlchemy
- PostgreSQL
- Pydantic
- python-dotenv

## Responsabilidades

### Recepción de eventos
- Recibir eventos enviados desde la landing y el blog.
- Validar el identificador del proyecto.
- Validar la ruta de la página.
- Validar el tipo de evento.
- Verificar el origen de las solicitudes.
- Aplicar límites de solicitudes por dirección IP.

### Procesamiento de métricas
- Calcular el total de visitas.
- Calcular el total de eventos.
- Identificar las páginas más visitadas.
- Consultar la evolución diaria de visitas.

### Seguridad
- Proteger las consultas administrativas mediante `X-API-Key`.
- Validar los orígenes permitidos para la recepción de eventos.
- Aplicar límites de solicitudes para reducir el abuso del endpoint público.

## Proyectos admitidos

La API reconoce dos identificadores:

| Identificador | Proyecto |
|---|---|
| `landing` | Landing page |
| `blog` | Blog |

Los eventos recibidos deben utilizar uno de estos identificadores.

## Arquitectura

| Componente | Responsabilidad |
|---|---|
| Controllers | Exponen los endpoints de recepción y consulta. |
| Services | Procesan las operaciones de métricas. |
| Repositories | Ejecutan las consultas y operaciones en la base de datos. |
| Models | Definen las entidades y esquemas de información. |
| Seguridad | Valida claves administrativas, orígenes y límites de solicitudes. |

## Estructura del proyecto

```text
Metrics-API/
├── controllers/
│   └── metricas_controller.py
├── models/
│   ├── evento.py
│   └── schemas.py
├── repositories/
│   └── evento_repository.py
├── services/
│   └── metricas_service.py
├── config.py
├── seguridad.py
├── database.py
├── main.py
├── requirements.txt
├── .env.example
└── README.md
```

## Instalación y ejecución

### Requisitos
- Python 3.11 o superior.
- PostgreSQL.
- Una base de datos propia para Metrics API.

### 1. Clonar el repositorio

```bash
git clone https://github.com/Eui18/Metrics-API.git
cd Metrics-API
```

### 2. Crear entorno virtual

```bash
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\activate
```

Linux/macOS:

```bash
source .venv/bin/activate
```

### 3. Instalar dependencias

```bash
pip install -r requirements.txt
```

### 4. Configurar variables de entorno

Crear el archivo `.env` a partir de `.env.example`:

```bash
copy .env.example .env
```

Configurar:

```env
DATABASE_URL=postgresql+psycopg2://usuario:contrasena@localhost:5432/metrics_db

METRICS_ADMIN_API_KEY=tu_metrics_admin_api_key

ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8001

RATE_LIMIT_PER_MINUTE=120
```

La clave `METRICS_ADMIN_API_KEY` debe coincidir con la configurada en CMS Core.

`ALLOWED_ORIGINS` define los orígenes autorizados para enviar eventos. En desarrollo puede utilizarse `*`, pero en producción se deben especificar los dominios permitidos.

`RATE_LIMIT_PER_MINUTE` establece el máximo de eventos por minuto por dirección IP.

No subir el archivo `.env` al repositorio.

### 5. Ejecutar la API

```bash
uvicorn main:app --host 0.0.0.0 --port 8002 --reload
```

## Endpoints

Todos los endpoints utilizan el prefijo `/api/v1`, excepto los endpoints de salud.

### Recepción de eventos

| Método | Endpoint | Acceso | Descripción |
|---|---|---|---|
| POST | `/api/v1/events` | Público con validación de origen y límite de solicitudes | Registrar evento de navegación. |

Ejemplo de solicitud:

```json
{
  "site_id": "landing",
  "page_path": "/",
  "event_type": "page_view"
}
```

Para el blog:

```json
{
  "site_id": "blog",
  "page_path": "/blog",
  "event_type": "page_view"
}
```

Los datos se validan antes de almacenarse.

### Consulta de métricas

Las siguientes rutas requieren el encabezado `X-API-Key`:

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/api/v1/projects/{project_id}/events` | Consultar eventos registrados. |
| GET | `/api/v1/projects/{project_id}/metrics` | Obtener resumen de métricas. |
| GET | `/api/v1/projects/{project_id}/pages` | Consultar páginas más visitadas. |
| GET | `/api/v1/projects/{project_id}/timeline` | Consultar evolución diaria de visitas. |

Los parámetros de consulta disponibles incluyen límites para controlar la cantidad de resultados.

### Estado del servicio

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/` | Comprobar que Metrics API está funcionando. |
| GET | `/api/health` | Consultar estado del servicio. |

## Integración con Builder API

Builder API puede insertar un script de seguimiento en los archivos HTML publicados.

Cuando una persona visita una página, el script envía un evento a:

```text
POST /api/v1/events
```

Metrics API valida el origen, aplica el límite de solicitudes y almacena el evento.

## Integración con CMS Core

CMS Core consulta Metrics API utilizando la clave administrativa configurada en `METRICS_ADMIN_API_KEY`.

Las consultas permiten obtener:

- Resumen de visitas.
- Páginas más visitadas.
- Evolución diaria de visitas.
- Eventos registrados.

CMS Core presenta esta información en el panel de analíticas.

## Documentación

Con el servicio en ejecución:

- Swagger UI: http://localhost:8002/docs
- ReDoc: http://localhost:8002/redoc

## Consideraciones

- Metrics API mantiene su propia base de datos.
- Los proyectos admitidos son `landing` y `blog`.
- La recepción de eventos no requiere la clave administrativa, pero sí pasa por las validaciones de origen y límite de solicitudes.
- Las consultas administrativas requieren `X-API-Key`.
- El limitador actual utiliza almacenamiento en memoria del proceso; no comparte contadores entre varias instancias.
- Las estadísticas dependen de los eventos que realmente se reciban. No se generan visitas ficticias.