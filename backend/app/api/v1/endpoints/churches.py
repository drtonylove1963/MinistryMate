from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database.base import get_db
from app.models.user import User
from app.schemas.church import (
    ChurchCreate, ChurchUpdate, ChurchResponse, ChurchList,
    ChurchSettings
)
from app.core.security import get_current_active_user, require_minimum_church_admin
from app.crud import church
from app.core.permissions import require_church_management

router = APIRouter()

@router.post("/", response_model=ChurchResponse)
def create_church(
    church_in: ChurchCreate,
    current_user: User = Depends(require_minimum_church_admin),
    db: Session = Depends(get_db)
) -> ChurchResponse:
    """Create a new church."""
    # Validate subdomain
    if not church.validate_subdomain(db, church_in.subdomain):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Subdomain already taken"
        )

    church_obj = church.create(db, obj_in=church_in)
    return church_obj

@router.get("/", response_model=ChurchList)
def get_churches(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None, description="Search by name or location"),
    current_user: User = Depends(require_minimum_church_admin),
    db: Session = Depends(get_db)
) -> ChurchList:
    """Get list of churches."""
    if search:
        churches_list = church.search_churches(db, search_term=search, skip=skip, limit=limit)
    else:
        churches_list = church.get_multi(db, tenant_id=current_user.church_id, skip=skip, limit=limit)

    total = church.count(db, tenant_id=current_user.church_id)
    pages = (total + limit - 1) // limit

    return ChurchList(
        churches=churches_list,
        total=total,
        page=skip // limit + 1,
        size=limit,
        pages=pages
    )

@router.get("/{church_id}", response_model=ChurchResponse)
def get_church(
    church_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> ChurchResponse:
    """Get church by ID."""
    church_obj = church.get(db, id=church_id, tenant_id=current_user.church_id)
    if not church_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Church not found"
        )
    return church_obj

@router.put("/{church_id}", response_model=ChurchResponse)
def update_church(
    church_id: int,
    church_in: ChurchUpdate,
    current_user: User = Depends(require_church_management),
    db: Session = Depends(get_db)
) -> ChurchResponse:
    """Update church information."""
    church_obj = church.get(db, id=church_id, tenant_id=current_user.church_id)
    if not church_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Church not found"
        )

    updated_church = church.update(db, db_obj=church_obj, obj_in=church_in)
    return updated_church

@router.delete("/{church_id}")
def delete_church(
    church_id: int,
    current_user: User = Depends(require_minimum_church_admin),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Delete church."""
    church_obj = church.get(db, id=church_id, tenant_id=current_user.church_id)
    if not church_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Church not found"
        )

    church.remove(db, id=church_id, tenant_id=current_user.church_id)
    return {"message": "Church deleted successfully"}

@router.get("/{church_id}/stats", response_model=Dict[str, Any])
def get_church_stats(
    church_id: int,
    current_user: User = Depends(get_current_active_user),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Get church statistics."""
    church_obj = church.get(db, id=church_id, tenant_id=current_user.church_id)
    if not church_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Church not found"
        )

    stats = church.get_church_stats(db, church_id)
    return stats

@router.get("/{church_id}/settings", response_model=Dict[str, Any])
def get_church_settings(
    church_id: int,
    current_user: User = Depends(require_church_management),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Get church settings."""
    church_settings = church.get_church_with_settings(db, church_id)
    if not church_settings:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Church not found"
        )
    return church_settings

@router.put("/{church_id}/settings", response_model=Dict[str, Any])
def update_church_settings(
    church_id: int,
    settings: ChurchSettings,
    current_user: User = Depends(require_church_management),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Update church settings."""
    church_obj = church.get(db, id=church_id, tenant_id=current_user.church_id)
    if not church_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Church not found"
        )

    updated_church = church.update_settings(db, church_id, settings.dict())
    return {"message": "Settings updated successfully"}

@router.get("/subdomain/{subdomain}/check", response_model=Dict[str, Any])
def check_subdomain_availability(
    subdomain: str,
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Check if subdomain is available."""
    is_available = church.validate_subdomain(db, subdomain)
    return {
        "subdomain": subdomain,
        "available": is_available
    }

@router.post("/{church_id}/activate", response_model=Dict[str, Any])
def activate_church(
    church_id: int,
    current_user: User = Depends(require_minimum_church_admin),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Activate church."""
    church_obj = church.get(db, id=church_id, tenant_id=current_user.church_id)
    if not church_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Church not found"
        )

    church.update_subscription_status(db, church_id, "active")
    return {"message": "Church activated successfully"}

@router.post("/{church_id}/deactivate", response_model=Dict[str, Any])
def deactivate_church(
    church_id: int,
    current_user: User = Depends(require_minimum_church_admin),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Deactivate church."""
    church_obj = church.get(db, id=church_id, tenant_id=current_user.church_id)
    if not church_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Church not found"
        )

    church.update_subscription_status(db, church_id, "inactive")
    return {"message": "Church deactivated successfully"}

@router.get("/domains/list", response_model=List[str])
def get_church_domains(
    current_user: User = Depends(require_minimum_church_admin),
    db: Session = Depends(get_db)
) -> List[str]:
    """Get all church domains."""
    return church.get_church_domains(db)