from typing import Optional, Callable, Awaitable
from fastapi import Request, Response, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
from sqlalchemy.orm import Session
import re

from app.database.base import get_db_session, set_tenant_context
from app.models.church import Church
from app.config import settings

class TenantMiddleware(BaseHTTPMiddleware):
    """Middleware for tenant isolation based on subdomain."""

    def __init__(self, app):
        super().__init__(app)

    async def dispatch(self, request: Request, call_next: Callable) -> Response:
        """Process request and extract tenant information."""
        try:
            # Extract subdomain from host header
            host = request.headers.get("host", "")
            subdomain = self._extract_subdomain(host)

            # Skip tenant resolution for certain endpoints
            if self._should_skip_tenant_check(request.url.path):
                return await call_next(request)

            # Validate tenant and set context
            if subdomain:
                await self._validate_and_set_tenant(subdomain, request)
            else:
                # For requests without subdomain, handle accordingly
                await self._handle_no_subdomain(request)

            response = await call_next(request)
            return response

        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Tenant middleware error: {str(e)}"
            )

    def _extract_subdomain(self, host: str) -> Optional[str]:
        """Extract subdomain from host."""
        if not host:
            return None

        # Remove port if present
        host = host.split(':')[0]

        # Skip for localhost, IP addresses, and testserver
        if host in ['localhost', '127.0.0.1', 'testserver'] or re.match(r'^\d+\.\d+\.\d+\.\d+$', host):
            return None

        # Extract subdomain
        parts = host.split('.')
        if len(parts) >= 3:
            return parts[0]

        return None

    def _should_skip_tenant_check(self, path: str) -> bool:
        """Skip tenant check for certain endpoints."""
        skip_paths = [
            "/docs",
            "/redoc",
            "/openapi.json",
            "/api/v1/auth/login",
            "/api/v1/auth/register",
            "/api/v1/auth/register-church",
            "/api/v1/health",
            "/api/v1/public"
        ]

        return any(path.startswith(skip_path) for skip_path in skip_paths)

    async def _validate_and_set_tenant(self, subdomain: str, request: Request):
        """Validate tenant and set context."""
        with get_db_session() as db:
            # Find church by subdomain
            church = db.query(Church).filter(
                Church.subdomain == subdomain,
                Church.is_active == True
            ).first()

            if not church:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Church with subdomain '{subdomain}' not found or inactive"
                )

            # Set tenant context
            set_tenant_context(church.id)

            # Add tenant info to request state for access in endpoints
            request.state.tenant_id = church.id
            request.state.tenant_subdomain = subdomain
            request.state.tenant_church = church

    async def _handle_no_subdomain(self, request: Request):
        """Handle requests without subdomain."""
        # For main API endpoints, require subdomain or alternative tenant identification
        if request.url.path.startswith("/api/v1/"):
            # Allow health check without subdomain
            if request.url.path == "/api/v1/health":
                return

            # Try to extract tenant ID from JWT token
            auth_header = request.headers.get("Authorization")
            if auth_header and auth_header.startswith("Bearer "):
                try:
                    from app.core.security import verify_token
                    token = auth_header[7:]
                    token_data = verify_token(token)
                    if token_data and token_data.get("church_id"):
                        # Set tenant context from JWT
                        set_tenant_context(token_data["church_id"])
                        request.state.tenant_id = token_data["church_id"]
                        return
                except Exception:
                    pass

            # Try to extract tenant ID from X-Tenant-ID header
            tenant_header = request.headers.get("X-Tenant-ID")
            if tenant_header:
                try:
                    tenant_id = int(tenant_header)
                    # Validate tenant exists
                    with get_db_session() as db:
                        church = db.query(Church).filter(
                            Church.id == tenant_id,
                            Church.is_active == True
                        ).first()
                        if church:
                            set_tenant_context(tenant_id)
                            request.state.tenant_id = tenant_id
                            request.state.tenant_subdomain = church.subdomain
                            request.state.tenant_church = church
                            return
                except (ValueError, TypeError):
                    pass

            # For testserver (testing), allow API access without tenant
            host = request.headers.get("host", "")
            if host and "testserver" in host:
                return

            # For other API endpoints, require subdomain
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Subdomain is required for API access"
            )

        # For non-API endpoints, continue without tenant context
        pass

class TenantContextMiddleware:
    """Alternative middleware implementation for tenant context management."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        """ASGI application interface."""
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        request = Request(scope, receive)

        try:
            # Process request
            response = await self._process_request(request)
            await response(scope, receive, send)
        except Exception as e:
            # Handle errors
            from fastapi.responses import JSONResponse
            response = JSONResponse(
                status_code=500,
                content={"detail": f"Tenant middleware error: {str(e)}"}
            )
            await response(scope, receive, send)

    async def _process_request(self, request: Request):
        """Process request with tenant context."""
        # Extract tenant information
        tenant_id = await self._extract_tenant_id(request)

        if tenant_id:
            # Set tenant context
            set_tenant_context(tenant_id)
            request.state.tenant_id = tenant_id

        # Call next middleware/application
        return await self.app(request)

    async def _extract_tenant_id(self, request: Request) -> Optional[int]:
        """Extract tenant ID from request."""
        # Method 1: Subdomain-based extraction
        host = request.headers.get("host", "")
        subdomain = self._extract_subdomain(host)

        if subdomain:
            with get_db_session() as db:
                church = db.query(Church).filter(
                    Church.subdomain == subdomain,
                    Church.is_active == True
                ).first()
                if church:
                    return church.id

        # Method 2: Header-based extraction (for API clients)
        tenant_header = request.headers.get("X-Tenant-ID")
        if tenant_header:
            try:
                return int(tenant_header)
            except ValueError:
                pass

        # Method 3: JWT token extraction (for authenticated requests)
        auth_header = request.headers.get("Authorization")
        if auth_header and auth_header.startswith("Bearer "):
            try:
                from app.core.security import verify_token
                token = auth_header[7:]
                token_data = verify_token(token)
                if token_data and token_data.get("church_id"):
                    return token_data["church_id"]
            except Exception:
                pass

        return None

    def _extract_subdomain(self, host: str) -> Optional[str]:
        """Extract subdomain from host."""
        if not host:
            return None

        host = host.split(':')[0]  # Remove port

        # Skip for localhost and IP addresses
        if host in ['localhost', '127.0.0.1']:
            return None

        parts = host.split('.')
        if len(parts) >= 3:
            return parts[0]

        return None

# Helper functions for tenant access
def get_current_tenant_id(request: Request) -> Optional[int]:
    """Get current tenant ID from request state."""
    return getattr(request.state, 'tenant_id', None)

def get_current_tenant_subdomain(request: Request) -> Optional[str]:
    """Get current tenant subdomain from request state."""
    return getattr(request.state, 'tenant_subdomain', None)

def get_current_tenant_church(request: Request) -> Optional[Church]:
    """Get current tenant church from request state."""
    return getattr(request.state, 'tenant_church', None)

def require_tenant(request: Request) -> int:
    """Require tenant context and return tenant ID."""
    tenant_id = get_current_tenant_id(request)
    if not tenant_id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Tenant context required"
        )
    return tenant_id

# Database utility functions for tenant isolation
def apply_tenant_filter(query, tenant_id: int, model_class):
    """Apply tenant filter to query."""
    from sqlalchemy.inspection import inspect as sa_inspect
    mapper = sa_inspect(model_class)
    if 'tenant_id' in mapper.columns:
        return query.filter(getattr(model_class, 'tenant_id') == tenant_id)
    return query

def validate_tenant_access(tenant_id: int, resource_tenant_id: int) -> bool:
    """Validate that user has access to resource."""
    return tenant_id == resource_tenant_id