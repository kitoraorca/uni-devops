import psycopg2
from fastapi import Response
from prometheus_client import (
    CONTENT_TYPE_LATEST,
    Counter,
    Gauge,
    Histogram,
    generate_latest,
)

from database import DB_CONFIG


HTTP_REQUESTS = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "path", "status"],
)

HTTP_ERRORS = Counter(
    "http_errors_total",
    "Total HTTP errors",
    ["status"],
)

HTTP_DURATION = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration in seconds",
    ["method", "path"],
)

APP_UP = Gauge(
    "app_up",
    "Application status",
)

DATABASE_UP = Gauge(
    "app_database_up",
    "Database availability",
)

REGISTRATIONS = Counter(
    "beetles_registrations_total",
    "Successful user registrations",
)

APP_UP.set(1)


def database_is_up():
    try:
        conn = psycopg2.connect(
            **DB_CONFIG,
            connect_timeout=3,
        )
        conn.close()
        DATABASE_UP.set(1)
        return True
    except psycopg2.Error:
        DATABASE_UP.set(0)
        return False


def metrics_endpoint():
    database_is_up()

    return Response(
        content=generate_latest(),
        media_type=CONTENT_TYPE_LATEST,
    )
