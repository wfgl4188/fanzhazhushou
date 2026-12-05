from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class reserved for mappings to existing MySQL tables."""
