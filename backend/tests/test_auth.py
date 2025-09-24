import pytest
from fastapi import status

def test_login_success(client, test_user):
    """Test successful login."""
    login_data = {
        "email": test_user.email,
        "password": "testpassword",
        "church_id": test_user.church_id
    }

    response = client.post("/api/v1/auth/login", json=login_data)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert "access_token" in data
    assert "refresh_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == test_user.email

def test_login_invalid_credentials(client, test_user):
    """Test login with invalid credentials."""
    login_data = {
        "email": test_user.email,
        "password": "wrongpassword",
        "church_id": test_user.church_id
    }

    response = client.post("/api/v1/auth/login", json=login_data)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED

def test_login_nonexistent_user(client):
    """Test login with non-existent user."""
    login_data = {
        "email": "nonexistent@example.com",
        "password": "anypassword",
        "church_id": 999
    }

    response = client.post("/api/v1/auth/login", json=login_data)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED

def test_register_church_success(client):
    """Test successful church registration."""
    registration_data = {
        "church_name": "New Test Church",
        "subdomain": "newtestchurch",
        "admin_email": "admin@newtestchurch.com",
        "admin_password": "SecurePassword123",
        "admin_first_name": "John",
        "admin_last_name": "Doe",
        "admin_phone": "555-0123"
    }

    response = client.post("/api/v1/auth/register-church", json=registration_data)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert "church_id" in data
    assert "admin_user_id" in data
    assert data["subdomain"] == "newtestchurch"

def test_register_church_duplicate_subdomain(client, test_church):
    """Test church registration with duplicate subdomain."""
    registration_data = {
        "church_name": "Duplicate Church",
        "subdomain": test_church.subdomain,
        "admin_email": "admin2@example.com",
        "admin_password": "SecurePassword123",
        "admin_first_name": "Jane",
        "admin_last_name": "Doe"
    }

    response = client.post("/api/v1/auth/register-church", json=registration_data)
    assert response.status_code == status.HTTP_400_BAD_REQUEST

def test_register_user_success(client, test_church):
    """Test successful user registration."""
    registration_data = {
        "email": "newuser@example.com",
        "password": "SecurePassword123",
        "first_name": "New",
        "last_name": "User",
        "phone": "555-0123",
        "church_id": test_church.id
    }

    response = client.post("/api/v1/auth/register", json=registration_data)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["email"] == "newuser@example.com"

def test_register_user_duplicate_email(client, test_user, test_church):
    """Test user registration with duplicate email."""
    registration_data = {
        "email": test_user.email,
        "password": "SecurePassword123",
        "first_name": "Duplicate",
        "last_name": "User",
        "church_id": test_church.id
    }

    response = client.post("/api/v1/auth/register", json=registration_data)
    assert response.status_code == status.HTTP_400_BAD_REQUEST

def test_get_current_user(auth_headers, client, test_user):
    """Test getting current user information."""
    response = client.get("/api/v1/auth/me", headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert data["user"]["email"] == test_user.email

def test_get_current_user_unauthorized(client):
    """Test getting current user without authentication."""
    response = client.get("/api/v1/auth/me")
    assert response.status_code == status.HTTP_401_UNAUTHORIZED

def test_refresh_token_success(client, test_user):
    """Test token refresh."""
    # First login to get refresh token
    login_data = {
        "email": test_user.email,
        "password": "testpassword",
        "church_id": test_user.church_id
    }

    login_response = client.post("/api/v1/auth/login", json=login_data)
    assert login_response.status_code == status.HTTP_200_OK
    refresh_token = login_response.json()["refresh_token"]

    # Now refresh the token
    refresh_data = {
        "refresh_token": refresh_token
    }

    response = client.post("/api/v1/auth/refresh", json=refresh_data)
    assert response.status_code == status.HTTP_200_OK

    data = response.json()
    assert "access_token" in data

def test_refresh_token_invalid(client):
    """Test token refresh with invalid token."""
    refresh_data = {
        "refresh_token": "invalid_token"
    }

    response = client.post("/api/v1/auth/refresh", json=refresh_data)
    assert response.status_code == status.HTTP_401_UNAUTHORIZED

def test_change_password_success(auth_headers, client, test_user):
    """Test successful password change."""
    password_data = {
        "current_password": "testpassword",
        "new_password": "NewSecurePassword123",
        "confirm_password": "NewSecurePassword123"
    }

    response = client.post("/api/v1/auth/change-password", json=password_data, headers=auth_headers)
    assert response.status_code == status.HTTP_200_OK

    # Verify login with new password works
    login_data = {
        "email": test_user.email,
        "password": "NewSecurePassword123",
        "church_id": test_user.church_id
    }

    response = client.post("/api/v1/auth/login", json=login_data)
    assert response.status_code == status.HTTP_200_OK

def test_change_password_wrong_current_password(auth_headers, client):
    """Test password change with wrong current password."""
    password_data = {
        "current_password": "wrongpassword",
        "new_password": "NewSecurePassword123",
        "confirm_password": "NewSecurePassword123"
    }

    response = client.post("/api/v1/auth/change-password", json=password_data, headers=auth_headers)
    assert response.status_code == status.HTTP_400_BAD_REQUEST

def test_password_mismatch(auth_headers, client):
    """Test password change with mismatched passwords."""
    password_data = {
        "current_password": "testpassword",
        "new_password": "NewSecurePassword123",
        "confirm_password": "DifferentPassword123"
    }

    response = client.post("/api/v1/auth/change-password", json=password_data, headers=auth_headers)
    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY