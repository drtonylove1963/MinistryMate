# Frontend Docker Setup Guide

This guide explains how to set up and run the MinistryMate frontend using Docker. The frontend uses a multi-stage Docker build with separate configurations for development and production environments.

## Quick Start

### Development
```bash
# Start development environment with hot reload
docker-compose --profile dev up frontend-dev
```

### Production
```bash
# Build and run production build
docker-compose --profile production up frontend
```

## Multi-Stage Build Process

The Dockerfile uses three stages:

1. **Dependencies Stage**: Installs production dependencies
2. **Development Stage**: Full Node.js environment with hot reload
3. **Build Stage**: Creates optimized production build
4. **Production Stage**: Serves static files using Nginx

### Dependencies Stage
- Uses Node.js 18 Alpine
- Installs only production dependencies
- Creates a clean dependency layer

### Development Stage
- Uses Node.js 18 Alpine
- Installs all dependencies including dev dependencies
- Supports hot reload with volume mounts
- Runs on port 3000

### Build Stage
- Creates optimized production build
- Uses .env.production for build-time variables
- Generates static assets and optimizes them

### Production Stage
- Uses lightweight Nginx Alpine image
- Serves static files efficiently
- Includes security headers and caching
- Runs on port 80

## Environment Variables

### Required Variables
- `VITE_API_BASE_URL`: Backend API URL (development: `http://api:8000`, production: `http://api:8000`)
- `VITE_APP_URL`: Frontend application URL (development: `http://localhost:3000`, production: `http://localhost:80`)

### Optional Variables
- `VITE_DOCKER_ENV`: Set to `true` when running in Docker (automatically set)
- `VITE_DEV_MODE`: Enable development features (default: `true` in development, `false` in production)
- `VITE_ENABLE_DEBUG_LOGGING`: Enable debug logging (default: `true` in development, `false` in production)
- `VITE_ENABLE_ANALYTICS`: Enable analytics tracking (default: `false` in development, `true` in production)
- `VITE_ENABLE_ERROR_REPORTING`: Enable error reporting (default: `true` in both)
- `VITE_ENABLE_PERFORMANCE_MONITORING`: Enable performance monitoring (default: `false` in development, `true` in production)

## Running Environments

### Development Environment
```bash
# Start with hot reload
docker-compose --profile dev up frontend-dev

# View logs
docker-compose logs -f frontend-dev

# Stop services
docker-compose stop frontend-dev
```

**Features:**
- Hot reload enabled with volume mounts
- Development tools available
- Debug logging enabled
- API proxy configured for Docker service networking

### Production Environment
```bash
# Build and start production
docker-compose --profile production up --build frontend

# View logs
docker-compose logs -f frontend

# Stop services
docker-compose stop frontend
```

**Features:**
- Optimized builds with code splitting
- Nginx serving with caching
- Security headers enabled
- Production-only optimizations
- Static asset serving with proper caching

## Service Configuration

### Docker Compose Profiles

#### Development Profile
```yaml
frontend-dev:
  build:
    context: ../frontend
    dockerfile: Dockerfile
    target: development
  ports:
    - "3000:3000"
  volumes:
    - ../frontend:/app
    - /app/node_modules
  environment:
    - VITE_API_BASE_URL=http://api:8000
    - VITE_APP_URL=http://localhost:3000
  healthcheck:
    test: ["CMD", "curl", "-f", "http://localhost:3000"]
    interval: 30s
    timeout: 10s
    retries: 3
    start_period: 40s
```

#### Production Profile
```yaml
frontend:
  build:
    context: ../frontend
    dockerfile: Dockerfile
    target: production
  ports:
    - "80:80"
  environment:
    - VITE_API_BASE_URL=http://api:8000
    - VITE_APP_URL=http://localhost:80
  healthcheck:
    test: ["CMD", "curl", "-f", "http://localhost:80"]
    interval: 30s
    timeout: 10s
    retries: 3
    start_period: 40s
```

## Nginx Configuration

The production Nginx server includes:

### Security Features
- Content Security Policy (CSP)
- XSS Protection
- Frame Options
- Referrer Policy
- Hidden server tokens

### Performance Optimizations
- Gzip compression
- Static asset caching (1 year for immutable assets)
- Efficient connection handling
- Keep-alive connections

### React Router Support
- Fallback to index.html for client-side routing
- API proxy to backend service
- Proper handling of static files

### Cache Strategy
- JavaScript/CSS: 1 year with immutable cache
- Images: 1 year caching
- HTML: No cache (for SPA routing)
- API responses: No cache

## Vite Configuration

The Vite configuration is optimized for Docker environments:

### Development Features
- Host binding to `0.0.0.0` for Docker networking
- File watching with polling for Docker compatibility
- Conditional debug logging based on environment
- API proxy configuration for service discovery

### Production Features
- Optimized builds with code splitting
- Terser minification
- Source map generation control
- Build-time environment variable injection

### Docker-Specific Optimizations
- Conditional polling based on `VITE_DOCKER_ENV`
- Service-aware proxy configuration
- Build-time constants injection

## Troubleshooting

### Common Issues

#### 1. Hot Reload Not Working in Development
**Problem:** Changes to code don't trigger reload
**Solution:** Ensure volume mounts are properly configured
```bash
# Check if files are mounted
docker-compose exec frontend-dev ls -la /app/src

# Check file permissions
docker-compose exec frontend-dev ls -la /app
```

#### 2. API Connection Issues
**Problem:** Frontend can't connect to backend API
**Solution:** Verify VITE_API_BASE_URL and service networking
```bash
# Test API connectivity from frontend container
docker-compose exec frontend-dev curl http://api:8000/api/v1/health

# Check if API service is running
docker-compose ps api
```

#### 3. Build Failures
**Problem:** Docker build fails during npm install or build
**Solution:** Check package.json and clear build cache
```bash
# Clear Docker build cache
docker builder prune

# Check package.json
npm install --dry-run

# Build without cache
docker-compose build --no-cache frontend
```

#### 4. Port Conflicts
**Problem:** Port 3000 or 80 already in use
**Solution:** Change port mapping in docker-compose.yml
```yaml
ports:
  - "3001:3000"  # Use different host port
```

#### 5. Environment Variables Not Loading
**Problem:** VITE_ variables not available in build
**Solution:** Verify .env file location and Docker build context
```bash
# Check environment variables in container
docker-compose exec frontend-dev env | grep VITE_

# Verify .env files exist
ls -la frontend/.env*
```

#### 6. Nginx Issues in Production
**Problem:** Nginx fails to start or serve files
**Solution:** Check nginx configuration and file permissions
```bash
# Check nginx configuration
docker-compose exec frontend nginx -t

# Check if files exist in nginx directory
docker-compose exec frontend ls -la /usr/share/nginx/html
```

### Debug Commands

#### Check Container Status
```bash
docker-compose ps frontend-dev
docker-compose ps frontend
```

#### View Real-time Logs
```bash
docker-compose logs -f frontend-dev
docker-compose logs -f frontend
```

#### Enter Container for Debugging
```bash
docker-compose exec frontend-dev sh
docker-compose exec frontend sh
```

#### Check Health Status
```bash
docker-compose exec frontend-dev curl http://localhost:3000
docker-compose exec frontend curl http://localhost:80
```

#### Test API Proxy
```bash
# Test API proxy from frontend container
docker-compose exec frontend curl http://localhost/api/v1/health

# Test direct API access
docker-compose exec frontend curl http://api:8000/api/v1/health
```

### Development vs Production Issues

#### Development Environment Issues
- **Volume mounts not working**: Check file permissions and Docker Desktop settings
- **Hot reload slow**: Exclude node_modules from watches in IDE
- **Memory issues**: Increase Docker Desktop memory allocation
- **File watching issues**: Ensure polling is enabled for Docker

#### Production Environment Issues
- **Build size too large**: Check for unnecessary dependencies in package.json
- **Caching issues**: Clear browser cache and verify Cache-Control headers
- **SSL/Certificate issues**: Configure proper SSL certificates in production
- **Static asset serving**: Verify nginx configuration and file paths

## Best Practices

### Development
- Use volume mounts for hot reload
- Keep node_modules outside mounted volume
- Use consistent environment variables
- Monitor memory usage during development
- Enable debug logging for troubleshooting

### Production
- Always build with `--build` flag for updates
- Use specific image tags for reproducible builds
- Monitor Nginx error logs for issues
- Implement proper SSL termination in production
- Use CDN for static assets when possible

### Security
- Never commit secrets to environment files
- Use secure values for production builds
- Regularly update base images for security patches
- Implement proper CORS policies
- Use Content Security Policy headers

## File Structure

```
frontend/
├── Dockerfile              # Multi-stage build configuration
├── nginx.conf              # Production Nginx configuration
├── .env                    # Development environment variables
├── .env.production         # Production environment variables
├── vite.config.ts          # Vite configuration with Docker support
├── src/                    # Application source code
├── package.json            # Dependencies and scripts
└── README_DOCKER_SETUP.md  # This documentation
```

## Support

For issues or questions:
1. Check this documentation for common problems
2. Verify Docker and Docker Compose versions
3. Check system resources and permissions
4. Review container logs for specific error messages
5. Test connectivity between services using docker-compose exec

## Integration with Backend

The frontend is designed to work seamlessly with the MinistryMate backend:

### Service Discovery
- Frontend communicates with backend using Docker service name `api`
- API requests are proxied through Nginx in production
- Environment variables handle different network configurations

### Health Checks
- Both frontend and backend services include health checks
- Docker Compose waits for healthy services before starting dependent services
- Automated monitoring of service availability

### Environment Consistency
- Shared configuration across services
- Production builds use optimized settings
- Development builds include debugging features