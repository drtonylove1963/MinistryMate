from sqlalchemy import create_engine, text
from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import QueuePool
from contextlib import contextmanager
import threading

from app.config import settings

# Lazy engine creation
_engine = None

def get_engine():
    """Get or create the database engine lazily."""
    global _engine
    if _engine is None:
        _engine = create_engine(
            settings.DATABASE_URL,
            poolclass=QueuePool,
            pool_size=20,
            max_overflow=30,
            pool_pre_ping=True,
            pool_recycle=3600
        )
    return _engine

# Module-level Engine object for compatibility (lazily initialized on first access)
engine = get_engine()

def get_session_factory():
    """Get the session factory lazily."""
    return sessionmaker(autocommit=False, autoflush=False, bind=get_engine())

# Session factory (module-level for compatibility, lazily initialized)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=get_engine())

# Thread-local storage for tenant context
tenant_context = threading.local()

@contextmanager
def get_db_session():
    """Database session context manager with tenant isolation."""
    session = SessionLocal()
    try:
        # Set tenant context if available (PostgreSQL only)
        if hasattr(tenant_context, 'current_tenant_id') and settings.ENABLE_PG_TENANT_GUC:
            if session.bind.dialect.name == 'postgresql':
                try:
                    session.execute(text("SET app.tenant_id = :tid"), {"tid": tenant_context.current_tenant_id})
                except Exception:
                    # Ignore failures if custom GUC is not supported
                    pass
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()

def get_db():
    """FastAPI dependency for database session."""
    with get_db_session() as session:
        yield session

def set_tenant_context(tenant_id: int):
    """Set the current tenant context."""
    tenant_context.current_tenant_id = tenant_id

def get_current_tenant_id() -> int:
    """Get the current tenant context."""
    return getattr(tenant_context, 'current_tenant_id', None)

@as_declarative()
class Base:
    """Base class for SQLAlchemy models."""
    id: int
    __name__: str

    # Generate __tablename__ automatically
    @declared_attr
    def __tablename__(cls) -> str:
        return cls.__name__.lower()

class TenantMixin:
    """Mixin for tenant-aware models. (DEPRECATED - Use app.models.base.TenantMixin instead)"""

    def get_tenant_id(self):
        """Get the tenant ID for this record."""
        return getattr(self, 'church_id', None)

    @classmethod
    def get_tenant_filtered_query(cls, session: Session, tenant_id: int):
        """Get a query filtered by tenant ID."""
        return session.query(cls).filter(cls.church_id == tenant_id)