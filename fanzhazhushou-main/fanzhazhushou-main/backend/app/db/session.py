from collections.abc import Generator

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine
from sqlalchemy.orm import Session, sessionmaker

from app.core.config import get_settings

settings = get_settings()

engine: Engine = create_engine(
    settings.sqlalchemy_database_uri,
    echo=settings.mysql_echo,
    pool_pre_ping=True,
    pool_recycle=settings.db_pool_recycle,
    pool_size=settings.db_pool_size,
    max_overflow=settings.db_max_overflow,
    future=True,
)

SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, expire_on_commit=False, future=True)


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def ping_database() -> dict[str, object]:
    with engine.connect() as connection:
        database = connection.execute(text("SELECT DATABASE() AS db_name")).scalar_one()
        version = connection.execute(text("SELECT VERSION() AS version")).scalar_one()
        table_count = connection.execute(
            text(
                "SELECT COUNT(*) FROM information_schema.tables "
                "WHERE table_schema = DATABASE()"
            )
        ).scalar_one()

    return {
        "ok": True,
        "database": database,
        "version": version,
        "tableCount": int(table_count),
    }
