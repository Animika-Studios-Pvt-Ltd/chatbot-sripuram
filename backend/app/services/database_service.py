from typing import Any, Dict, List, Optional
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from app.config.settings import get_settings

_engine: Optional[Engine] = None


def get_engine() -> Engine:
    global _engine
    if _engine is None:
        settings = get_settings()
        if not settings.NEON_DATABASE_URL:
            raise RuntimeError("NEON_DATABASE_URL is not configured.")
        db_url = settings.NEON_DATABASE_URL
        if db_url.startswith("postgresql://"):
            db_url = db_url.replace("postgresql://", "postgresql+psycopg2://", 1)
        _engine = create_engine(
            db_url,
            pool_size=5,
            max_overflow=5,
            pool_pre_ping=True,
            pool_recycle=300,
        )
    return _engine


def execute_readonly_query(
    sql: str, params: Optional[Dict[str, Any]] = None
) -> List[Dict[str, Any]]:
    """Execute a validated SELECT query in a read-only transaction with timeout and row cap."""
    settings = get_settings()
    engine = get_engine()

    with engine.connect() as conn:
        conn.execute(text("SET TRANSACTION READ ONLY"))
        conn.execute(
            text(f"SET LOCAL statement_timeout = {int(settings.DB_STATEMENT_TIMEOUT_MS)}")
        )
        result = conn.execute(text(sql), params or {})
        rows = result.fetchmany(settings.MAX_QUERY_ROWS)
        return [dict(row._mapping) for row in rows]


def check_database_health() -> bool:
    try:
        rows = execute_readonly_query("SELECT 1 AS ok")
        return len(rows) == 1 and rows[0].get("ok") == 1
    except Exception:
        return False
