import pytest
from fastapi import status

def test_create_church_success(super_admin_headers, client):
    """Test successful church creation."""
    church_data = {
        "name": "New Church",
        "subdomain": "newchurch",
        "description": "A new test church",
        "address": "456 Church St",
        "city": "Churchville",
        "state": "CV",
        "postal_code": "67890",
        "phone": "555-0456",
        "email": "info@newchurch.com",
        "max_members": 200
    }

    response = client.post("/api/v1/churches/", json=church_data, headers=super_admin_headers)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["name"] == "New Church"
    assert data["subdomain"] == "newchurch"

def test_create_church_unauthorized(auth_headers, client):
    """Test church creation without sufficient permissions."""
    church_data = {
        "name": "Unauthorized Church",
        "subdomain": "unauthorized",
        "description": "Should not be created"
    }

    response = client.post("/api/v1/churches/", json=church_data, headers=auth_headers)
    assert response.status_code == status.HTTP_403_FORBIDDEN

def test_create_church_duplicate_subdomain(super_admin_headers, client, test_church):
    """Test church creation with duplicate subdomain."""
    church_data = {
        "name": "Duplicate Church",
        "subdomain": test_church.subdomain,
        "description": "Should not be created"
    }

    response = client.post("/api/v1/churches/", json=church_data, headers=super_admin_headers)
    assert response.status_code == status.HTTP_400_BAD_REQUEST

def test_get_churches_list(auth_headers, client, test_church):
    """Test getting list of churches."""
    response = client.get("/api/v1/churches/", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert "churches" in data
    assert "total" in data
    assert "pages" in data
    assert len(data["churches"]) >= 1

def test_get_church_by_id_success(auth_headers, client, test_church):
    """Test getting church by ID."""
    response = client.get(f"/api/v1/churches/{test_church.id}", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["id"] == test_church.id
    assert data["name"] == test_church.name

def test_get_church_by_id_not_found(auth_headers, client):
    """Test getting non-existent church."""
    response = client.get("/api/v1/churches/99999", headers=auth_headers)
    assert response.status_code == status.HTTP_404_NOT_FOUND

def test_update_church_success(super_admin_headers, client, test_church):
    """Test successful church update."""
    update_data = {
        "name": "Updated Church Name",
        "description": "Updated description",
        "phone": "555-0987"
    }

    response = client.put(f"/api/v1/churches/{test_church.id}", json=update_data, headers=super_admin_headers)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["name"] == "Updated Church Name"
    assert data["description"] == "Updated description"
    assert data["phone"] == "555-0987"

def test_update_church_unauthorized(auth_headers, client, test_church):
    """Test church update without sufficient permissions."""
    update_data = {
        "name": "Unauthorized Update"
    }

    response = client.put(f"/api/v1/churches/{test_church.id}", json=update_data, headers=auth_headers)
    assert response.status_code == status.HTTP_403_FORBIDDEN

def test_update_church_not_found(super_admin_headers, client):
    """Test updating non-existent church."""
    update_data = {
        "name": "Non-existent Update"
    }

    response = client.put("/api/v1/churches/99999", json=update_data, headers=super_admin_headers)
    assert response.status_code == status.HTTP_404_NOT_FOUND

def test_delete_church_success(super_admin_headers, client, test_church):
    """Test successful church deletion."""
    response = client.delete(f"/api/v1/churches/{test_church.id}", headers=super_admin_headers)
    assert response.status_code == status.HTTP_200_OK

    # Verify church is deleted
    get_response = client.get(f"/api/v1/churches/{test_church.id}", headers=super_admin_headers)
    assert get_response.status_code == status.HTTP_404_NOT_FOUND

def test_delete_church_unauthorized(auth_headers, client, test_church):
    """Test church deletion without sufficient permissions."""
    response = client.delete(f"/api/v1/churches/{test_church.id}", headers=auth_headers)
    assert response.status_code == status.HTTP_403_FORBIDDEN

def test_get_church_stats(auth_headers, client, test_church):
    """Test getting church statistics."""
    response = client.get(f"/api/v1/churches/{test_church.id}/stats", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert "total_members" in data
    assert "active_members" in data
    assert "total_users" in data
    assert "active_users" in data

def test_search_churches(auth_headers, client, test_church):
    """Test searching churches."""
    response = client.get("/api/v1/churches/?search=Test", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert len(data["churches"]) >= 1

def test_check_subdomain_availability(client, test_church):
    """Test checking subdomain availability."""
    # Check existing subdomain
    response = client.get(f"/api/v1/churches/subdomain/{test_church.subdomain}/check")
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["subdomain"] == test_church.subdomain
    assert data["available"] is False

    # Check available subdomain
    response = client.get("/api/v1/churches/subdomain/availablesubdomain/check")
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["subdomain"] == "availablesubdomain"
    assert data["available"] is True

def test_activate_church(super_admin_headers, client, test_church):
    """Test church activation."""
    response = client.post(f"/api/v1/churches/{test_church.id}/activate", headers=super_admin_headers)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["message"] == "Church activated successfully"

def test_deactivate_church(super_admin_headers, client, test_church):
    """Test church deactivation."""
    response = client.post(f"/api/v1/churches/{test_church.id}/deactivate", headers=super_admin_headers)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["message"] == "Church deactivated successfully"