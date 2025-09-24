from typing import TypeVar, Generic, Type, Optional, List, Dict, Any
from fastapi.encoders import jsonable_encoder
from pydantic import BaseModel
from sqlalchemy.orm import Session
from sqlalchemy import and_, or_

from app.database.base import get_current_tenant_id
from app.middleware.tenant import apply_tenant_filter

# Define generic types
ModelType = TypeVar("ModelType")
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)

class CRUDBase(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    """Base CRUD class with generic methods for create, read, update, delete."""

    def __init__(self, model: Type[ModelType]):
        """
        CRUD object with default methods to Create, Read, Update, Delete (CRUD).
        """
        self.model = model

    def get_tenant_filtered_query(self, db: Session, tenant_id: int):
        """Get tenant-filtered query."""
        query = db.query(self.model)
        return apply_tenant_filter(query, tenant_id, self.model)

    def get(self, db: Session, id: int, tenant_id: int) -> Optional[ModelType]:
        """Get record by ID with tenant filtering."""
        query = self.get_tenant_filtered_query(db, tenant_id)
        return query.filter(self.model.id == id).first()

    def get_multi(
        self,
        db: Session,
        tenant_id: int,
        *,
        skip: int = 0,
        limit: int = 100,
        filters: Optional[Dict[str, Any]] = None,
        search: Optional[str] = None,
        search_fields: Optional[List[str]] = None,
        order_by: Optional[str] = None,
        order_direction: str = "asc"
    ) -> List[ModelType]:
        """Get multiple records with pagination, filtering, and search."""
        query = self.get_tenant_filtered_query(db, tenant_id)

        # Apply filters
        if filters:
            for field, value in filters.items():
                if hasattr(self.model, field) and value is not None:
                    if isinstance(value, str) and value.lower() == "null":
                        query = query.filter(getattr(self.model, field).is_(None))
                    elif isinstance(value, list):
                        query = query.filter(getattr(self.model, field).in_(value))
                    else:
                        query = query.filter(getattr(self.model, field) == value)

        # Apply search
        if search and search_fields:
            search_conditions = []
            for field in search_fields:
                if hasattr(self.model, field):
                    search_conditions.append(getattr(self.model, field).ilike(f"%{search}%"))
            if search_conditions:
                query = query.filter(or_(*search_conditions))

        # Apply ordering
        if order_by and hasattr(self.model, order_by):
            order_column = getattr(self.model, order_by)
            if order_direction.lower() == "desc":
                query = query.order_by(order_column.desc())
            else:
                query = query.order_by(order_column.asc())

        # Apply pagination
        return query.offset(skip).limit(limit).all()

    def create(self, db: Session, *, obj_in: CreateSchemaType, tenant_id: int) -> ModelType:
        """Create new record with tenant context."""
        obj_in_data = jsonable_encoder(obj_in)

        # Add tenant_id if model has it
        if hasattr(self.model, 'tenant_id'):
            obj_in_data['tenant_id'] = tenant_id

        db_obj = self.model(**obj_in_data)
        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def create_multi(
        self, db: Session, *, objs_in: List[CreateSchemaType], tenant_id: int
    ) -> List[ModelType]:
        """Create multiple records with tenant context."""
        db_objs = []
        for obj_in in objs_in:
            obj_in_data = jsonable_encoder(obj_in)

            # Add tenant_id if model has it
            if hasattr(self.model, 'tenant_id'):
                obj_in_data['tenant_id'] = tenant_id

            db_obj = self.model(**obj_in_data)
            db.add(db_obj)
            db_objs.append(db_obj)

        db.commit()
        for db_obj in db_objs:
            db.refresh(db_obj)
        return db_objs

    def update(
        self,
        db: Session,
        *,
        db_obj: ModelType,
        obj_in: UpdateSchemaType
    ) -> ModelType:
        """Update existing record."""
        obj_data = jsonable_encoder(db_obj)
        if isinstance(obj_in, dict):
            update_data = obj_in
        else:
            update_data = obj_in.dict(exclude_unset=True)

        for field, value in update_data.items():
            if hasattr(db_obj, field):
                setattr(db_obj, field, value)

        db.add(db_obj)
        db.commit()
        db.refresh(db_obj)
        return db_obj

    def remove(self, db: Session, *, id: int, tenant_id: int) -> ModelType:
        """Delete record by ID with tenant filtering."""
        obj = self.get(db, id=id, tenant_id=tenant_id)
        if obj:
            db.delete(obj)
            db.commit()
        return obj

    def remove_multi(
        self, db: Session, *, ids: List[int], tenant_id: int
    ) -> List[ModelType]:
        """Delete multiple records by IDs with tenant filtering."""
        query = self.get_tenant_filtered_query(db, tenant_id)
        query = query.filter(self.model.id.in_(ids))
        objs = query.all()

        for obj in objs:
            db.delete(obj)
        db.commit()
        return objs

    def count(
        self,
        db: Session,
        tenant_id: int,
        filters: Optional[Dict[str, Any]] = None,
        search: Optional[str] = None,
        search_fields: Optional[List[str]] = None
    ) -> int:
        """Count records with filtering and search."""
        query = self.get_tenant_filtered_query(db, tenant_id)

        # Apply filters
        if filters:
            for field, value in filters.items():
                if hasattr(self.model, field) and value is not None:
                    if isinstance(value, str) and value.lower() == "null":
                        query = query.filter(getattr(self.model, field).is_(None))
                    elif isinstance(value, list):
                        query = query.filter(getattr(self.model, field).in_(value))
                    else:
                        query = query.filter(getattr(self.model, field) == value)

        # Apply search
        if search and search_fields:
            search_conditions = []
            for field in search_fields:
                if hasattr(self.model, field):
                    search_conditions.append(getattr(self.model, field).ilike(f"%{search}%"))
            if search_conditions:
                query = query.filter(or_(*search_conditions))

        return query.count()

    def exists(self, db: Session, id: int, tenant_id: int) -> bool:
        """Check if record exists by ID with tenant filtering."""
        query = self.get_tenant_filtered_query(db, tenant_id)
        return query.filter(self.model.id == id).first() is not None

    def get_by_field(
        self,
        db: Session,
        field_name: str,
        field_value: Any,
        tenant_id: int
    ) -> Optional[ModelType]:
        """Get record by field value with tenant filtering."""
        if not hasattr(self.model, field_name):
            return None

        query = self.get_tenant_filtered_query(db, tenant_id)
        return query.filter(getattr(self.model, field_name) == field_value).first()

    def get_multi_by_field(
        self,
        db: Session,
        field_name: str,
        field_value: Any,
        tenant_id: int
    ) -> List[ModelType]:
        """Get multiple records by field value with tenant filtering."""
        if not hasattr(self.model, field_name):
            return []

        query = self.get_tenant_filtered_query(db, tenant_id)
        return query.filter(getattr(self.model, field_name) == field_value).all()

    def get_distinct_values(
        self,
        db: Session,
        field_name: str,
        tenant_id: int,
        filters: Optional[Dict[str, Any]] = None
    ) -> List[Any]:
        """Get distinct values for a field with tenant filtering."""
        if not hasattr(self.model, field_name):
            return []

        query = self.get_tenant_filtered_query(db, tenant_id)

        # Apply filters
        if filters:
            for field, value in filters.items():
                if hasattr(self.model, field) and value is not None:
                    if isinstance(value, str) and value.lower() == "null":
                        query = query.filter(getattr(self.model, field).is_(None))
                    elif isinstance(value, list):
                        query = query.filter(getattr(self.model, field).in_(value))
                    else:
                        query = query.filter(getattr(self.model, field) == value)

        return query.distinct(getattr(self.model, field_name)).all()

    def bulk_update(
        self,
        db: Session,
        *,
        updates: List[Dict[str, Any]],
        tenant_id: int
    ) -> List[ModelType]:
        """Bulk update records."""
        for update_data in updates:
            if 'id' not in update_data:
                continue

            db_obj = self.get(db, id=update_data['id'], tenant_id=tenant_id)
            if db_obj:
                for field, value in update_data.items():
                    if field != 'id' and hasattr(db_obj, field):
                        setattr(db_obj, field, value)
                db.add(db_obj)

        db.commit()
        return updates

    def get_with_relationships(
        self,
        db: Session,
        id: int,
        tenant_id: int,
        relationships: Optional[List[str]] = None
    ) -> Optional[ModelType]:
        """Get record with relationships."""
        query = self.get_tenant_filtered_query(db, tenant_id)

        if relationships:
            for relationship in relationships:
                if hasattr(self.model, relationship):
                    from sqlalchemy.orm import joinedload
                    query = query.options(joinedload(getattr(self.model, relationship)))

        return query.filter(self.model.id == id).first()