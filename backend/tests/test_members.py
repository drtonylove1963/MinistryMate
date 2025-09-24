import pytest
from fastapi import status
from datetime import date

def test_create_member_success(auth_headers, client, test_user, test_church):
    """Test successful member creation."""
    member_data = {
        "user_id": test_user.id,
        "church_id": test_church.id,
        "membership_date": date.today().isoformat(),
        "status": "active",
        "gender": "male",
        "address": "123 Member St",
        "city": "Member City",
        "skills": "Teaching, Music"
    }

    response = client.post("/api/v1/members/", json=member_data, headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["user_id"] == test_user.id
    assert data["status"] == "active"
    assert data["skills"] == "Teaching, Music"

def test_create_member_unauthorized(client, test_user, test_church):
    """Test member creation without authentication."""
    member_data = {
        "user_id": test_user.id,
        "church_id": test_church.id,
        "membership_date": date.today().isoformat(),
        "status": "active"
    }

    response = client.post("/api/v1/members/", json=member_data)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED

def test_create_member_insufficient_permissions(client, test_user, test_church, db_session):
    """Test member creation without pastor permissions."""
    # Create a regular user (member role)
    from app.models.user import User, UserRole
    from app.core.security import get_password_hash

    regular_user = User(
        email="regular@example.com",
        hashed_password=get_password_hash("password"),
        first_name="Regular",
        last_name="User",
        role=UserRole.MEMBER,
        church_id=test_church.id,
        email_verified=True,
        tenant_id=test_church.id
    )

    db_session.add(regular_user)
    db_session.commit()
    db_session.refresh(regular_user)

    # Login as regular user
    login_data = {
        "email": "regular@example.com",
        "password": "password",
        "church_id": test_church.id
    }

    login_response = client.post("/api/v1/auth/login", json=login_data)
    token = login_response.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    member_data = {
        "user_id": test_user.id,
        "church_id": test_church.id,
        "membership_date": date.today().isoformat(),
        "status": "active"
    }

    response = client.post("/api/v1/members/", json=member_data, headers=headers)
    assert response.status_code == status.HTTP_403_FORBIDDEN

def test_get_members_list(auth_headers, client, test_member):
    """Test getting list of members."""
    response = client.get("/api/v1/members/", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert "members" in data
    assert "total" in data
    assert "pages" in data
    assert len(data["members"]) >= 1

def test_get_member_by_id_success(auth_headers, client, test_member):
    """Test getting member by ID."""
    response = client.get(f"/api/v1/members/{test_member.id}", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["id"] == test_member.id
    assert data["user_id"] == test_member.user_id

def test_get_member_by_id_not_found(auth_headers, client):
    """Test getting non-existent member."""
    response = client.get("/api/v1/members/99999", headers=auth_headers)
    assert response.status_code == status.HTTP_404_NOT_FOUND

def test_update_member_success(auth_headers, client, test_member):
    """Test successful member update."""
    update_data = {
        "status": "baptized",
        "skills": "Updated skills: Teaching, Leadership",
        "ministry_involvement": "Youth Ministry, Worship Team"
    }

    response = client.put(f"/api/v1/members/{test_member.id}", json=update_data, headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["status"] == "baptized"
    assert data["skills"] == "Updated skills: Teaching, Leadership"
    assert data["ministry_involvement"] == "Youth Ministry, Worship Team"

def test_delete_member_success(auth_headers, client, test_member):
    """Test successful member deletion."""
    response = client.delete(f"/api/v1/members/{test_member.id}", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK

    # Verify member is deleted
    get_response = client.get(f"/api/v1/members/{test_member.id}", headers=auth_headers)
    assert get_response.status_code == status.HTTP_404_NOT_FOUND

def test_get_active_members(auth_headers, client, test_member):
    """Test getting active members."""
    response = client.get("/api/v1/members/active/list", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1

def test_get_baptized_members(auth_headers, client, test_member):
    """Test getting baptized members."""
    # First update member to be baptized
    update_data = {
        "is_baptized": True,
        "baptism_date": date.today().isoformat()
    }
    client.put(f"/api/v1/members/{test_member.id}", json=update_data, headers=auth_headers)

    response = client.get("/api/v1/members/baptized/list", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1

def test_get_members_by_status(auth_headers, client, test_member):
    """Test getting members by status."""
    response = client.get("/api/v1/members/status/active", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1

def test_search_members(auth_headers, client, test_member):
    """Test searching members."""
    response = client.get("/api/v1/members/?search=Test", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert len(data["members"]) >= 1

def test_get_member_stats(auth_headers, client, test_member):
    """Test getting member statistics."""
    response = client.get("/api/v1/members/stats/summary", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert "total_members" in data
    assert "active_members" in data
    assert "baptized_members" in data
    assert "members_by_status" in data
    assert "age_groups" in data

def test_update_member_status(auth_headers, client, test_member):
    """Test updating member status."""
    response = client.post(f"/api/v1/members/{test_member.id}/status/inactive", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["message"] == "Member status updated to inactive"

    # Verify status was updated
    get_response = client.get(f"/api/v1/members/{test_member.id}", headers=auth_headers)
    member_data = get_response.json()
    assert member_data["status"] == "inactive"

def test_bulk_update_member_status(auth_headers, client, test_member):
    """Test bulk updating member status."""
    response = client.post(
        "/api/v1/members/bulk/status/active",
        json=[test_member.id],
        headers=auth_headers
    )
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert "updated_count" in data
    assert data["updated_count"] == 1

def test_export_members(auth_headers, client, test_member):
    """Test exporting member data."""
    response = client.get("/api/v1/members/export/data", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert isinstance(data, list)
    assert len(data) >= 1

    # Check if exported data contains expected fields
    export_item = data[0]
    assert "id" in export_item
    assert "user_id" in export_item
    assert "status" in export_item

def test_get_upcoming_birthdays(auth_headers, client, test_member):
    """Test getting upcoming birthdays."""
    response = client.get("/api/v1/members/birthdays/upcoming?days=30", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert isinstance(data, list)