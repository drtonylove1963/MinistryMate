from sqlalchemy import Column, Integer, DateTime, func, ForeignKey
from sqlalchemy.ext.declarative import as_declarative, declared_attr

@as_declarative()
class ModelBase:
    """Base declarative class for SQLAlchemy models."""
    id: int
    __name__: str

    @declared_attr
    def __tablename__(cls) -> str:
        return cls.__name__.lower()

# For backward compatibility
Base = ModelBase

class IdMixin:
    """Mixin for ID field."""
    id = Column(Integer, primary_key=True, index=True)

class TimestampMixin:
    """Mixin for timestamp fields."""
    created_at = Column(DateTime, default=func.now(), nullable=False)
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), nullable=False)

class TenantMixin:
    """Mixin for tenant-aware models."""

    @classmethod
    def get_tenant_query(cls, session, tenant_id):
        """Get query filtered by tenant ID."""
        return session.query(cls).filter(cls.church_id == tenant_id)

    @classmethod
    def get_tenant_filtered_query(cls, session, tenant_id):
        """Get query filtered by tenant ID."""
        return session.query(cls).filter(cls.church_id == tenant_id)

    @classmethod
    def create_tenant_filtered(cls, session, tenant_id, **kwargs):
        """Create instance with tenant ID."""
        instance = cls(church_id=tenant_id, **kwargs)
        session.add(instance)
        return instance

class BaseModel(Base, IdMixin, TimestampMixin):
    """Base model with common fields."""
    __abstract__ = True

class TenantModel(Base, IdMixin, TimestampMixin, TenantMixin):
    """Base model for tenant-aware entities."""
    __abstract__ = True