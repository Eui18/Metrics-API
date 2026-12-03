import secrets
import threading
import time
from collections import defaultdict, deque
from urllib.parse import urlparse

from fastapi import HTTPException, Request, Security, status
from fastapi.security import APIKeyHeader

import config

api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)

_rate_lock = threading.Lock()
_ip_hits: dict[str, deque[float]] = defaultdict(deque)


def reset_rate_limiter() -> None:
    with _rate_lock:
        _ip_hits.clear()


def verify_admin_api_key(api_key: str | None = Security(api_key_header)) -> None:
    """Protege las consultas administrativas de métricas y eventos."""
    if not config.METRICS_ADMIN_API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="METRICS_ADMIN_API_KEY no configurada en el servidor",
        )
    if not api_key or not secrets.compare_digest(
        api_key.encode("utf-8"), config.METRICS_ADMIN_API_KEY.encode("utf-8")
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="API key administrativa inválida o ausente (header X-API-Key)",
        )


def verify_event_origin(request: Request) -> None:
    """Si ALLOWED_ORIGINS no contiene '*', valida el header Origin/Referer."""
    if "*" in config.ALLOWED_ORIGINS:
        return

    origin = request.headers.get("origin", "").strip().rstrip("/")
    if not origin:
        referer = request.headers.get("referer", "").strip()
        if referer:
            parsed = urlparse(referer)
            if parsed.scheme and parsed.netloc:
                origin = f"{parsed.scheme}://{parsed.netloc}"

    if not origin or origin not in config.ALLOWED_ORIGINS:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Origen no autorizado para enviar eventos",
        )


def check_rate_limit(request: Request) -> None:
    """Límite por ventana deslizante de 60 segundos por IP para ingesta pública."""
    client_ip = request.client.host if request.client else "unknown"
    now = time.monotonic()
    cutoff = now - 60.0

    with _rate_lock:
        bucket = _ip_hits[client_ip]
        while bucket and bucket[0] < cutoff:
            bucket.popleft()
        if len(bucket) >= config.RATE_LIMIT_PER_MINUTE:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail="Límite de solicitudes excedido. Intenta de nuevo en unos segundos.",
            )
        bucket.append(now)
