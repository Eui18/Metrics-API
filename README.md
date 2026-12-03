# CMS Metrics API

Servicio independiente encargado de recibir, almacenar y consultar eventos de navegación de los proyectos administrados por el CMS.

Permite obtener información estadística de la landing page y el blog, como visitas totales, páginas más visitadas y evolución diaria de visitas.

Forma parte de una arquitectura modular compuesta por tres APIs independientes:

- **CMS Core API:** administra el contenido y consulta las estadísticas.
- **Builder API:** genera y publica los archivos HTML de la landing page.
- **Metrics API:** recibe, almacena y procesa los eventos de navegación.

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
- Mantener las claves y configuraciones sensibles en variables de entorno.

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
├── Dockerfile
├── .dockerignore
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

Crear el archivo `.env` a partir de `.env.example`.

Windows:

```powershell
copy .env.example .env
```

Linux/macOS:

```bash
cp .env.example .env
```

Configurar las siguientes variables:

```env
DATABASE_URL=postgresql+psycopg2://usuario:contrasena@localhost:5432/metrics_db

METRICS_ADMIN_API_KEY=tu_metrics_admin_api_key

ALLOWED_ORIGINS=http://localhost:3000,http://localhost:3001

RATE_LIMIT_PER_MINUTE=120
```

Descripción:

- `DATABASE_URL`: cadena de conexión a PostgreSQL.
- `METRICS_ADMIN_API_KEY`: clave para proteger las consultas administrativas.
- `ALLOWED_ORIGINS`: orígenes autorizados para enviar eventos desde el navegador.
- `RATE_LIMIT_PER_MINUTE`: máximo de solicitudes por minuto por IP observada por la aplicación.

La clave `METRICS_ADMIN_API_KEY` debe coincidir con la configurada en CMS Core.

En producción, `ALLOWED_ORIGINS` debe contener los dominios reales de Landing-Vio y Blog-Vio, separados por comas. No se recomienda utilizar `*` en producción.

No subir el archivo `.env` al repositorio.

### 5. Ejecutar la API

```bash
uvicorn main:app --host 0.0.0.0 --port 8002 --reload
```

La API estará disponible en:

```text
http://localhost:8002
```

## Endpoints

Todos los endpoints principales utilizan el prefijo `/api/v1`, excepto los endpoints de salud.

### Recepción de eventos

| Método | Endpoint | Acceso | Descripción |
|---|---|---|---|
| POST | `/api/v1/events` | Público con validación de origen y límite de solicitudes | Registrar evento de navegación. |

Ejemplo de solicitud para la landing:

```json
{
  "site_id": "landing",
  "page_path": "/",
  "event_type": "page_view"
}
```

Ejemplo de solicitud para el blog:

```json
{
  "site_id": "blog",
  "page_path": "/blog",
  "event_type": "page_view"
}
```

El endpoint devuelve HTTP `201 Created` cuando el evento se registra correctamente.

Los datos se validan antes de almacenarse.

### Consulta de métricas

Las siguientes rutas requieren el encabezado `X-API-Key`:

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/api/v1/projects/{project_id}/events` | Consultar eventos registrados. |
| GET | `/api/v1/projects/{project_id}/metrics` | Obtener resumen de métricas. |
| GET | `/api/v1/projects/{project_id}/pages` | Consultar páginas más visitadas. |
| GET | `/api/v1/projects/{project_id}/timeline` | Consultar evolución diaria de visitas. |

Los identificadores admitidos son `landing` y `blog`.

Parámetros de consulta:

- `events`: `limit` entre 1 y 500, valor predeterminado 100.
- `pages`: `limit` entre 1 y 100, valor predeterminado 10.
- `timeline`: `limit` entre 1 y 90, valor predeterminado 30.

La evolución diaria devuelve los días seleccionados en orden cronológico.

### Estado del servicio

| Método | Endpoint | Descripción |
|---|---|---|
| GET | `/` | Comprobar que Metrics API está funcionando. |
| GET | `/api/health` | Consultar estado del servicio. |

## Integración con Builder API

Builder API puede insertar un script de seguimiento en los archivos HTML publicados de la landing.

Cuando una persona visita la página, el script envía un evento a:

```text
POST /api/v1/events
```

El evento contiene:

- Identificador del proyecto.
- Ruta de la página visitada.
- Tipo de evento.

Para la landing se utiliza el identificador `landing`.

Metrics API valida el origen, aplica el límite de solicitudes y almacena el evento.

La generación y publicación del HTML corresponde exclusivamente a Builder API.

## Integración con Blog-Vio

Blog-Vio puede enviar eventos de navegación a Metrics API utilizando el endpoint público de recepción.

Para las visitas del blog se utiliza el identificador `blog`.

Cada evento registra la ruta visitada y el tipo de evento correspondiente.

## Integración con CMS Core

CMS Core consulta Metrics API utilizando la clave administrativa configurada en `METRICS_ADMIN_API_KEY`.

Las consultas permiten obtener:

- Resumen de visitas.
- Total de eventos.
- Páginas más visitadas.
- Evolución diaria de visitas.
- Eventos registrados.

CMS Core presenta esta información en el panel administrativo de analíticas.

Las consultas administrativas requieren el encabezado:

```http
X-API-Key: tu_metrics_admin_api_key
```

## Seguridad y CORS

Metrics API utiliza `CORSMiddleware` para permitir solicitudes desde los orígenes configurados en `ALLOWED_ORIGINS`.

Se permiten los métodos necesarios para consultar y registrar eventos, así como el encabezado `Content-Type`.

La recepción de eventos no requiere la clave administrativa. Sin embargo, sí pasa por las validaciones de origen y límite de solicitudes.

La validación de origen es una medida complementaria y no sustituye la autenticación. Las consultas administrativas sí requieren la clave `X-API-Key`.

El limitador actual utiliza almacenamiento en memoria del proceso. Por lo tanto, los contadores no se comparten entre varias instancias y se reinician cuando el proceso se reinicia.

En despliegues detrás de un proxy inverso, debe revisarse la configuración para identificar correctamente la IP del cliente.

## Docker

El repositorio incluye un `Dockerfile` basado en Python 3.12 que instala las dependencias y ejecuta Uvicorn en el puerto `8002`.

La configuración de PostgreSQL y las variables de entorno se proporcionan durante el despliegue mediante el entorno de ejecución o Docker Compose.

## Documentación

Con el servicio en ejecución:

- Swagger UI: http://localhost:8002/docs
- ReDoc: http://localhost:8002/redoc
- OpenAPI JSON: http://localhost:8002/openapi.json

## Consideraciones

- Metrics API mantiene su propia base de datos.
- Los proyectos admitidos son `landing` y `blog`.
- La recepción de eventos no requiere la clave administrativa, pero sí pasa por las validaciones de origen y límite de solicitudes.
- Las consultas administrativas requieren `X-API-Key`.
- Los eventos se almacenan en PostgreSQL.
- El limitador actual utiliza memoria del proceso y no comparte contadores entre varias instancias.
- Las estadísticas dependen de los eventos que realmente se reciban.
- No se generan visitas ficticias.
- Las claves y credenciales deben mantenerse en variables de entorno.