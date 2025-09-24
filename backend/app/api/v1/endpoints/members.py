from typing import Optional, List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session

from app.database.base import get_db
from app.models.user import User
from app.models.member import MemberStatus, Gender
from app.schemas.member import (
    MemberCreate, MemberUpdate, MemberResponse, MemberList,
    MemberSummary, MemberStats
)
from app.core.security import (
    get_current_active_user, get_current_church_user,
    require_minimum_pastor
)
from app.crud import member, user
from app.core.permissions import require_member_management

router = APIRouter()

@router.post("/", response_model=MemberResponse)
def create_member(
    member_in: MemberCreate,
    current_user: User = Depends(require_minimum_pastor),
    db: Session = Depends(get_db)
) -> MemberResponse:
    """Create a new member."""
    # Validate user exists and belongs to the same church
    user_obj = user.get(db, id=member_in.user_id, tenant_id=current_user.church_id)
    if not user_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="User not found or does not belong to this church"
        )

    # Check if member profile already exists
    existing_member = member.get_by_user_id(db, member_in.user_id, current_user.church_id)
    if existing_member:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Member profile already exists for this user"
        )

    member_obj = member.create(db, obj_in=member_in)
    return member_obj

@router.get("/", response_model=MemberList)
def get_members(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    search: Optional[str] = Query(None, description="Search by name, email, or other fields"),
    status: Optional[MemberStatus] = Query(None, description="Filter by status"),
    gender: Optional[Gender] = Query(None, description="Filter by gender"),
    is_baptized: Optional[bool] = Query(None, description="Filter by baptism status"),
    current_user: User = Depends(get_current_church_user),
    db: Session = Depends(get_db)
) -> MemberList:
    """Get list of members."""
    filters = {}
    if status:
        filters["status"] = status
    if gender:
        filters["gender"] = gender
    if is_baptized is not None:
        filters["is_baptized"] = is_baptized

    search_fields = ["first_name", "last_name", "email", "skills", "ministry_involvement", "interests"]

    if search:
        members_list = member.search_members(
            db, current_user.church_id, search_term=search, skip=skip, limit=limit
        )
    else:
        members_list = member.get_multi(
            db, tenant_id=current_user.church_id, skip=skip, limit=limit,
            filters=filters, search_fields=search_fields
        )

    total = member.count(db, tenant_id=current_user.church_id, filters=filters)
    pages = (total + limit - 1) // limit

    return MemberList(
        members=members_list,
        total=total,
        page=skip // limit + 1,
        size=limit,
        pages=pages
    )

@router.get("/{member_id}", response_model=MemberResponse)
def get_member(
    member_id: int,
    current_user: User = Depends(get_current_church_user),
    db: Session = Depends(get_db)
) -> MemberResponse:
    """Get member by ID."""
    member_obj = member.get(db, id=member_id, tenant_id=current_user.church_id)
    if not member_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )

    # Add user information
    user_obj = user.get(db, id=member_obj.user_id, tenant_id=current_user.church_id)
    if user_obj:
        member_obj.user_info = user_obj.to_dict()

    return member_obj

@router.put("/{member_id}", response_model=MemberResponse)
def update_member(
    member_id: int,
    member_in: MemberUpdate,
    current_user: User = Depends(require_minimum_pastor),
    db: Session = Depends(get_db)
) -> MemberResponse:
    """Update member information."""
    member_obj = member.get(db, id=member_id, tenant_id=current_user.church_id)
    if not member_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )

    updated_member = member.update(db, db_obj=member_obj, obj_in=member_in)
    return updated_member

@router.delete("/{member_id}")
def delete_member(
    member_id: int,
    current_user: User = Depends(require_minimum_pastor),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Delete member."""
    member_obj = member.get(db, id=member_id, tenant_id=current_user.church_id)
    if not member_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )

    member.remove(db, id=member_id, tenant_id=current_user.church_id)
    return {"message": "Member deleted successfully"}

@router.get("/status/{status}", response_model=List[MemberSummary])
def get_members_by_status(
    status: MemberStatus,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_church_user),
    db: Session = Depends(get_db)
) -> List[MemberSummary]:
    """Get members by status."""
    members_list = member.get_members_by_status(
        db, status, current_user.church_id, skip=skip, limit=limit
    )
    return members_list

@router.get("/active/list", response_model=List[MemberSummary])
def get_active_members(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_church_user),
    db: Session = Depends(get_db)
) -> List[MemberSummary]:
    """Get active members."""
    members_list = member.get_active_members(
        db, current_user.church_id, skip=skip, limit=limit
    )
    return members_list

@router.get("/baptized/list", response_model=List[MemberSummary])
def get_baptized_members(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_church_user),
    db: Session = Depends(get_db)
) -> List[MemberSummary]:
    """Get baptized members."""
    members_list = member.get_baptized_members(
        db, current_user.church_id, skip=skip, limit=limit
    )
    return members_list

@router.get("/new/recent", response_model=List[MemberSummary])
def get_new_members(
    days: int = Query(30, ge=1, le=365, description="Number of days to look back"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_church_user),
    db: Session = Depends(get_db)
) -> List[MemberSummary]:
    """Get new members within specified days."""
    members_list = member.get_new_members(
        db, current_user.church_id, days=days, skip=skip, limit=limit
    )
    return members_list

@router.get("/birthdays/upcoming", response_model=List[MemberSummary])
def get_upcoming_birthdays(
    days: int = Query(30, ge=1, le=365, description="Number of days ahead to look"),
    limit: int = Query(50, ge=1, le=200, description="Maximum number of results"),
    current_user: User = Depends(get_current_church_user),
    db: Session = Depends(get_db)
) -> List[MemberSummary]:
    """Get members with upcoming birthdays."""
    members_list = member.get_upcoming_birthdays(
        db, current_user.church_id, days=days, limit=limit
    )
    return members_list

@router.get("/ministry/{ministry_name}", response_model=List[MemberSummary])
def get_members_by_ministry(
    ministry_name: str,
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_church_user),
    db: Session = Depends(get_db)
) -> List[MemberSummary]:
    """Get members involved in a specific ministry."""
    members_list = member.get_members_by_ministry(
        db, current_user.church_id, ministry_name, skip=skip, limit=limit
    )
    return members_list

@router.get("/stats/summary", response_model=MemberStats)
def get_member_stats(
    current_user: User = Depends(get_current_church_user),
    db: Session = Depends(get_db)
) -> MemberStats:
    """Get member statistics."""
    stats = member.get_member_stats(db, current_user.church_id)
    return stats

@router.post("/{member_id}/status/{status}", response_model=Dict[str, Any])
def update_member_status(
    member_id: int,
    status: MemberStatus,
    current_user: User = Depends(require_minimum_pastor),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Update member status."""
    member_obj = member.get(db, id=member_id, tenant_id=current_user.church_id)
    if not member_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Member not found"
        )

    member.update(db, db_obj=member_obj, obj_in={"status": status})
    return {"message": f"Member status updated to {status.value}"}

@router.post("/bulk/status/{status}", response_model=Dict[str, Any])
def bulk_update_member_status(
    member_ids: List[int],
    status: MemberStatus,
    current_user: User = Depends(require_minimum_pastor),
    db: Session = Depends(get_db)
) -> Dict[str, Any]:
    """Bulk update member status."""
    updated_members = member.bulk_update_status(
        db, member_ids, current_user.church_id, status
    )
    return {
        "message": f"Updated {len(updated_members)} members to {status.value}",
        "updated_count": len(updated_members)
    }

@router.get("/export/data", response_model=List[Dict[str, Any]])
def export_members(
    status: Optional[MemberStatus] = Query(None, description="Filter by status"),
    gender: Optional[Gender] = Query(None, description="Filter by gender"),
    ministry: Optional[str] = Query(None, description="Filter by ministry involvement"),
    current_user: User = Depends(get_current_church_user),
    db: Session = Depends(get_db)
) -> List[Dict[str, Any]]:
    """Export member data."""
    filters = {}
    if status:
        filters["status"] = status
    if gender:
        filters["gender"] = gender
    if ministry:
        filters["ministry_involvement"] = ministry

    members_list = member.get_members_for_export(db, current_user.church_id, filters)

    # Convert to export format
    export_data = []
    for member_obj in members_list:
        user_obj = user.get(db, id=member_obj.user_id, tenant_id=current_user.church_id)
        member_data = member_obj.to_dict()
        if user_obj:
            member_data.update({
                "email": user_obj.email,
                "phone": user_obj.phone,
                "first_name": user_obj.first_name,
                "last_name": user_obj.last_name
            })
        export_data.append(member_data)

    return export_data

@router.get("/anniversaries", response_model=List[MemberSummary])
def get_membership_anniversaries(
    years: int = Query(1, ge=1, le=50, description="Number of years of membership"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    current_user: User = Depends(get_current_church_user),
    db: Session = Depends(get_db)
) -> List[MemberSummary]:
    """Get members celebrating membership anniversaries."""
    members_list = member.get_members_for_anniversary(
        db, current_user.church_id, years, skip=skip, limit=limit
    )
    return members_list