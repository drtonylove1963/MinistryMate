#!/bin/bash

# SSL Certificate Setup Script for MinistryMate Production
# This script handles Let's Encrypt SSL certificate generation and renewal

set -e

# Configuration
DOMAIN_NAME="${DOMAIN_NAME:-localhost}"
SSL_DIR="${SSL_DIR:-./ssl}"
BACKUP_DIR="${SSL_DIR}/backup"
CERTBOT_EMAIL="${CERTBOT_EMAIL:-admin@${DOMAIN_NAME}}"
STAGING="${STAGING:-false}"
NGINX_CONF_PATH="${NGINX_CONF_PATH:-./nginx.conf}"
COMPOSE_FILE="${COMPOSE_FILE:-./docker-compose.yml}"
PRODUCTION_COMPOSE_FILE="${PRODUCTION_COMPOSE_FILE:-./docker-compose.production.yml}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Logging function
log() {
    echo -e "${GREEN}[$(date '+%Y-%m-%d %H:%M:%S')] $1${NC}"
}

warn() {
    echo -e "${YELLOW}[$(date '+%Y-%m-%d %H:%M:%S')] WARNING: $1${NC}"
}

error() {
    echo -e "${RED}[$(date '+%Y-%m-%d %H:%M:%S')] ERROR: $1${NC}"
}

# Check if running as root
check_root() {
    if [[ $EUID -ne 0 ]]; then
        error "This script must be run as root"
        exit 1
    fi
}

# Create necessary directories
create_directories() {
    log "Creating SSL directories..."
    mkdir -p "${SSL_DIR}"
    mkdir -p "${BACKUP_DIR}"
    mkdir -p "${SSL_DIR}/letsencrypt"
    chmod 700 "${SSL_DIR}"
    chmod 700 "${BACKUP_DIR}"
}

# Install dependencies
install_dependencies() {
    log "Installing dependencies..."

    # Check OS
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        if command -v apt-get &> /dev/null; then
            apt-get update
            apt-get install -y certbot nginx
        elif command -v yum &> /dev/null; then
            yum update -y
            yum install -y certbot nginx
        elif command -v dnf &> /dev/null; then
            dnf update -y
            dnf install -y certbot nginx
        else
            error "Unsupported Linux distribution"
            exit 1
        fi
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        if command -v brew &> /dev/null; then
            brew install certbot
        else
            error "Homebrew not found. Please install Homebrew first."
            exit 1
        fi
    else
        error "Unsupported operating system"
        exit 1
    fi
}

# Generate SSL certificate
generate_certificate() {
    log "Generating SSL certificate for ${DOMAIN_NAME}..."

    # Backup existing certificates
    if [[ -f "${SSL_DIR}/cert.pem" ]]; then
        log "Backing up existing certificates..."
        cp "${SSL_DIR}/cert.pem" "${BACKUP_DIR}/cert.pem.$(date +%Y%m%d_%H%M%S)"
        cp "${SSL_DIR}/key.pem" "${BACKUP_DIR}/key.pem.$(date +%Y%m%d_%H%M%S)"
    fi

    # Stop nginx if running
    if docker-compose ps nginx | grep -q "Up"; then
        log "Stopping nginx..."
        docker-compose stop nginx
    fi

    # Generate certificate
    if [[ "$STAGING" == "true" ]]; then
        log "Using Let's Encrypt staging environment..."
        certbot certonly --standalone \
            --staging \
            --email "${CERTBOT_EMAIL}" \
            --agree-tos \
            --no-eff-email \
            -d "${DOMAIN_NAME}"
    else
        log "Using Let's Encrypt production environment..."
        certbot certonly --standalone \
            --email "${CERTBOT_EMAIL}" \
            --agree-tos \
            --no-eff-email \
            -d "${DOMAIN_NAME}"
    fi

    # Copy certificates to SSL directory
    log "Copying certificates to SSL directory..."
    cp "/etc/letsencrypt/live/${DOMAIN_NAME}/fullchain.pem" "${SSL_DIR}/cert.pem"
    cp "/etc/letsencrypt/live/${DOMAIN_NAME}/privkey.pem" "${SSL_DIR}/key.pem"

    # Set proper permissions
    chmod 600 "${SSL_DIR}/cert.pem"
    chmod 600 "${SSL_DIR}/key.pem"

    log "SSL certificate generated successfully"
}

# Setup auto-renewal
setup_auto_renewal() {
    log "Setting up auto-renewal..."

    # Create renewal script
    cat > "${SSL_DIR}/renew-cert.sh" << 'EOF'
#!/bin/bash
# SSL Certificate Renewal Script

# Load configuration from config file
CONFIG_FILE="/opt/ministrymate/backend/.env.production"
if [[ -f "${CONFIG_FILE}" ]]; then
    source "${CONFIG_FILE}"
fi

DOMAIN_NAME="${DOMAIN_NAME:-localhost}"
SSL_DIR="${SSL_DIR:-/opt/ministrymate/backend/ssl}"
BACKUP_DIR="${SSL_DIR}/backup"

# Logging function
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

# Backup existing certificates
if [[ -f "${SSL_DIR}/cert.pem" ]]; then
    log "Backing up existing certificates..."
    cp "${SSL_DIR}/cert.pem" "${BACKUP_DIR}/cert.pem.$(date +%Y%m%d_%H%M%S)"
    cp "${SSL_DIR}/key.pem" "${BACKUP_DIR}/key.pem.$(date +%Y%m%d_%H%M%S)"
fi

# Renew certificate
log "Renewing SSL certificate..."
certbot renew --quiet

# Copy renewed certificates
if [[ -f "/etc/letsencrypt/live/${DOMAIN_NAME}/fullchain.pem" ]]; then
    cp "/etc/letsencrypt/live/${DOMAIN_NAME}/fullchain.pem" "${SSL_DIR}/cert.pem"
    cp "/etc/letsencrypt/live/${DOMAIN_NAME}/privkey.pem" "${SSL_DIR}/key.pem"

    # Set proper permissions
    chmod 600 "${SSL_DIR}/cert.pem"
    chmod 600 "${SSL_DIR}/key.pem"

    # Reload nginx
    cd /opt/ministrymate/backend
    if docker compose ps nginx 2>/dev/null | grep -q "Up"; then
        docker compose -f docker-compose.yml -f docker-compose.production.yml exec nginx nginx -s reload
    fi

    log "SSL certificate renewed successfully"
else
    log "No renewal needed or renewal failed"
fi
EOF

    chmod +x "${SSL_DIR}/renew-cert.sh"

    # Setup cron job
    log "Setting up cron job for automatic renewal..."
    (crontab -l 2>/dev/null; echo "0 2 * * * ${SSL_DIR}/renew-cert.sh") | crontab -

    log "Auto-renewal setup complete"
}

# Validate certificate
validate_certificate() {
    log "Validating SSL certificate..."

    if [[ ! -f "${SSL_DIR}/cert.pem" ]] || [[ ! -f "${SSL_DIR}/key.pem" ]]; then
        error "SSL certificate files not found"
        return 1
    fi

    # Check certificate expiration
    if command -v openssl &> /dev/null; then
        expiration_date=$(openssl x509 -enddate -noout -in "${SSL_DIR}/cert.pem" | cut -d= -f2)
        expiration_timestamp=$(date -d "$expiration_date" +%s)
        current_timestamp=$(date +%s)
        days_remaining=$(( (expiration_timestamp - current_timestamp) / 86400 ))

        log "Certificate expires on: $expiration_date"
        log "Days remaining: $days_remaining"

        if [[ $days_remaining -lt 30 ]]; then
            warn "Certificate expires in less than 30 days"
        fi
    fi

    log "SSL certificate validation complete"
}

# Test nginx configuration
test_nginx_config() {
    log "Testing nginx configuration..."

    if [[ -f "${NGINX_CONF_PATH}" ]]; then
        # Test nginx configuration syntax
        if command -v nginx &> /dev/null; then
            nginx -t -c "${NGINX_CONF_PATH}"
            log "Nginx configuration test passed"
        else
            warn "nginx command not found, skipping configuration test"
        fi
    else
        warn "Nginx configuration file not found at ${NGINX_CONF_PATH}"
    fi
}

# Setup SSL for Docker
setup_docker_ssl() {
    log "Setting up SSL for Docker environment..."

    # Create docker-compose override if not exists
    if [[ ! -f "${PRODUCTION_COMPOSE_FILE}" ]]; then
        log "Creating production docker-compose override..."
        cat > "${PRODUCTION_COMPOSE_FILE}" << EOF
version: '3.8'

services:
  nginx:
    volumes:
      - ./ssl:/etc/nginx/ssl:ro
    environment:
      - SSL_CERT_PATH=/etc/nginx/ssl/cert.pem
      - SSL_KEY_PATH=/etc/nginx/ssl/key.pem
    ports:
      - "80:80"
      - "443:443"
    restart: unless-stopped

  postgres:
    environment:
      - POSTGRES_USER=\${PROD_DB_USER}
      - POSTGRES_PASSWORD=\${PROD_DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./backups:/backups
    restart: unless-stopped

  redis:
    volumes:
      - redis_data:/data
      - ./redis.conf:/etc/redis/redis.conf:ro
    restart: unless-stopped

  api:
    env_file:
      - .env.production
    environment:
      - DB_HOST=postgres
      - DB_PORT=5432
      - DB_USER=\${PROD_DB_USER}
      - DB_PASSWORD=\${PROD_DB_PASSWORD}
      - DB_NAME=ministrymate
      - REDIS_URL=redis://redis:6379/0
      - CELERY_BROKER_URL=redis://redis:6379/1
      - CELERY_RESULT_BACKEND=redis://redis:6379/1
    restart: unless-stopped
    volumes:
      - ./app:/app/app
      - ./scripts:/scripts
      - uploads:/app/uploads
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/api/v1/health/db"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 60s

volumes:
  postgres_data:
  redis_data:
  uploads:
EOF
    fi

    log "Docker SSL setup complete"
}

# Display help
show_help() {
    echo "SSL Certificate Setup Script for MinistryMate Production"
    echo ""
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  -d, --domain DOMAIN      Domain name for SSL certificate"
    echo "  -e, --email EMAIL        Email for Let's Encrypt registration"
    echo "  -s, --staging            Use Let's Encrypt staging environment"
    echo "  -h, --help               Show this help message"
    echo ""
    echo "Environment Variables:"
    echo "  DOMAIN_NAME              Domain name (default: localhost)"
    echo "  CERTBOT_EMAIL            Email for Let's Encrypt (default: admin@DOMAIN_NAME)"
    echo "  SSL_DIR                  SSL directory (default: ./ssl)"
    echo "  STAGING                  Use staging environment (default: false)"
    echo ""
    echo "Examples:"
    echo "  $0 --domain example.com"
    echo "  $0 --domain example.com --email admin@example.com"
    echo "  $0 --domain example.com --staging"
}

# Main function
main() {
    # Parse command line arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            -d|--domain)
                DOMAIN_NAME="$2"
                shift 2
                ;;
            -e|--email)
                CERTBOT_EMAIL="$2"
                shift 2
                ;;
            -s|--staging)
                STAGING="true"
                shift
                ;;
            -h|--help)
                show_help
                exit 0
                ;;
            *)
                error "Unknown option: $1"
                show_help
                exit 1
                ;;
        esac
    done

    # Check prerequisites
    check_root

    # Execute setup steps
    create_directories
    install_dependencies
    generate_certificate
    setup_auto_renewal
    validate_certificate
    test_nginx_config
    setup_docker_ssl

    log "SSL setup complete!"
    log "Your SSL certificate is ready at ${SSL_DIR}/"
    log "Certificate will be automatically renewed"

    # Show next steps
    echo ""
    echo "Next steps:"
    echo "1. Update your DNS to point to this server"
    echo "2. Start the services with: docker-compose -f docker-compose.yml -f docker-compose.production.yml up -d"
    echo "3. Verify HTTPS access at: https://${DOMAIN_NAME}"
}

# Run main function
main "$@"