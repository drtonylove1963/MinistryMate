#!/bin/bash

# MinistryMate Production Deployment Script
# This script handles the complete deployment process for production environment

set -e

# Configuration
PROJECT_NAME="ministrymate"
DEPLOY_USER="${DEPLOY_USER:-$(whoami)}"
DEPLOY_DIR="${DEPLOY_DIR:-/opt/${PROJECT_NAME}}"
BACKUP_DIR="${DEPLOY_DIR}/backups"
LOG_DIR="${DEPLOY_DIR}/logs"
SSL_DIR="${DEPLOY_DIR}/ssl"
UPLOADS_DIR="${DEPLOY_DIR}/uploads"
ENV_FILE="${DEPLOY_DIR}/backend/.env.production"
COMPOSE_FILE="${DEPLOY_DIR}/backend/docker-compose.yml"
PRODUCTION_COMPOSE_FILE="${DEPLOY_DIR}/backend/docker-compose.production.yml"
HEALTH_CHECK_URL="${HEALTH_CHECK_URL:-http://localhost:80/api/health}"
ROLLBACK_ON_FAILURE="${ROLLBACK_ON_FAILURE:-true}"

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Logging function
log() {
    echo -e "${GREEN}[$(date '+%Y-%m-%d %H:%M:%S')] $1${NC}"
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" >> "${LOG_DIR}/deployment.log"
}

warn() {
    echo -e "${YELLOW}[$(date '+%Y-%m-%d %H:%M:%S')] WARNING: $1${NC}"
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] WARNING: $1" >> "${LOG_DIR}/deployment.log"
}

error() {
    echo -e "${RED}[$(date '+%Y-%m-%d %H:%M:%S')] ERROR: $1${NC}"
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] ERROR: $1" >> "${LOG_DIR}/deployment.log"
}

info() {
    echo -e "${BLUE}[$(date '+%Y-%m-%d %H:%M:%S')] INFO: $1${NC}"
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] INFO: $1" >> "${LOG_DIR}/deployment.log"
}

# Check if running as root or with sudo
check_privileges() {
    if [[ $EUID -ne 0 ]]; then
        warn "Script not running as root. Some operations may require sudo privileges."
        if ! sudo -n true 2>/dev/null; then
            error "This script requires sudo privileges. Please run with sudo or as root."
            exit 1
        fi
    fi
}

# Create necessary directories
create_directories() {
    log "Creating deployment directories..."
    sudo mkdir -p "${DEPLOY_DIR}"
    sudo mkdir -p "${BACKUP_DIR}"
    sudo mkdir -p "${LOG_DIR}"
    sudo mkdir -p "${SSL_DIR}"
    sudo mkdir -p "${UPLOADS_DIR}"
    sudo mkdir -p "${UPLOADS_DIR}/receipts"
    sudo mkdir -p "${UPLOADS_DIR}/documents"

    sudo chown -R "${DEPLOY_USER}:${DEPLOY_USER}" "${DEPLOY_DIR}"
    sudo chmod -R 755 "${DEPLOY_DIR}"
    sudo chmod 700 "${SSL_DIR}"

    log "Directories created successfully"
}

# Install dependencies
install_dependencies() {
    log "Installing system dependencies..."

    # Check OS
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        if command -v apt-get &> /dev/null; then
            sudo apt-get update
            sudo apt-get install -y \
                docker.io \
                docker-compose \
                curl \
                wget \
                git \
                nginx \
                certbot \
                python3-certbot-nginx \
                logrotate \
                fail2ban \
                ufw
        elif command -v yum &> /dev/null; then
            sudo yum update -y
            sudo yum install -y \
                docker \
                docker-compose \
                curl \
                wget \
                git \
                nginx \
                certbot \
                python3-certbot-nginx \
                logrotate \
                fail2ban
        elif command -v dnf &> /dev/null; then
            sudo dnf update -y
            sudo dnf install -y \
                docker \
                docker-compose \
                curl \
                wget \
                git \
                nginx \
                certbot \
                python3-certbot-nginx \
                logrotate \
                fail2ban
        else
            error "Unsupported Linux distribution"
            exit 1
        fi
    else
        error "Unsupported operating system"
        exit 1
    fi

    # Start and enable docker
    sudo systemctl start docker
    sudo systemctl enable docker

    # Add user to docker group
    sudo usermod -aG docker "${DEPLOY_USER}"

    log "Dependencies installed successfully"
}

# Clone or update repository
setup_repository() {
    local repo_url="${REPO_URL:-https://github.com/your-org/ministrymate.git}"
    local repo_branch="${REPO_BRANCH:-main}"

    log "Setting up repository..."

    if [[ ! -d "${DEPLOY_DIR}/.git" ]]; then
        info "Cloning repository..."
        git clone "${repo_url}" "${DEPLOY_DIR}"
        cd "${DEPLOY_DIR}"
        git checkout "${repo_branch}"
    else
        info "Updating repository..."
        cd "${DEPLOY_DIR}"
        git fetch origin
        git pull origin "${repo_branch}"
    fi

    log "Repository setup complete"
}

# Validate environment configuration
validate_environment() {
    log "Validating environment configuration..."

    local required_vars=(
        "DOMAIN_NAME"
        "JWT_SECRET_KEY"
        "PROD_DB_USER"
        "PROD_DB_PASSWORD"
        "PROD_DB_SUPERUSER"
        "PROD_DB_SUPERPASS"
        "SMTP_HOST"
        "SMTP_USER"
        "SMTP_PASSWORD"
        "STRIPE_PUBLISHABLE_KEY"
        "STRIPE_SECRET_KEY"
        "PAYPAL_CLIENT_ID"
        "PAYPAL_CLIENT_SECRET"
        "ORGANIZATION_NAME"
        "ADMIN_EMAIL"
    )

    local missing_vars=()

    for var in "${required_vars[@]}"; do
        if [[ -z "${!var}" ]]; then
            missing_vars+=("${var}")
        fi
    done

    if [[ ${#missing_vars[@]} -gt 0 ]]; then
        error "Missing required environment variables:"
        printf '%s\n' "${missing_vars[@]}"
        error "Please set these variables in your environment or .env file"
        exit 1
    fi

    log "Environment validation complete"
}

# Setup environment file
setup_environment() {
    log "Setting up environment file..."

    # Check if regeneration is forced or if file contains placeholders
    if [[ "${FORCE_ENV_REGENERATION}" == "true" ]] || [[ ! -f "${ENV_FILE}" ]] || grep -q '\${.*}' "${ENV_FILE}"; then
        info "Creating environment file from template..."

        # Export all environment variables for envsubst
        export DOMAIN_NAME SMTP_HOST SMTP_USER SMTP_PASSWORD SMTP_FROM SMTP_PORT
        export JWT_SECRET_KEY PROD_DB_USER PROD_DB_PASSWORD PROD_DB_SUPERUSER PROD_DB_SUPERPASS
        export STRIPE_PUBLISHABLE_KEY STRIPE_SECRET_KEY STRIPE_WEBHOOK_SECRET
        export PAYPAL_CLIENT_ID PAYPAL_CLIENT_SECRET PAYPAL_WEBHOOK_ID
        export ORGANIZATION_NAME ORGANIZATION_ADDRESS ORGANIZATION_PHONE ORGANIZATION_EMAIL
        export SIGNATURE_NAME SIGNATURE_TITLE ADMIN_EMAIL ALLOWED_HOSTS CORS_ORIGINS
        export REDIS_PASSWORD ALT_DOMAINS

        # Use envsubst to substitute variables
        envsubst < "${DEPLOY_DIR}/backend/.env.production.template" > "${ENV_FILE}"

        chmod 600 "${ENV_FILE}"
        info "Environment file created successfully"
    else
        info "Environment file already exists and contains no placeholders"
    fi

    log "Environment setup complete"
}

# Create backup before deployment
create_backup() {
    log "Creating backup before deployment..."

    local backup_timestamp=$(date +%Y%m%d_%H%M%S)
    local backup_path="${BACKUP_DIR}/backup_${backup_timestamp}"

    mkdir -p "${backup_path}"

    # Backup database
    if docker-compose ps postgres | grep -q "Up"; then
        info "Backing up database..."
        docker-compose exec postgres pg_dump -U "${PROD_DB_USER}" ministrymate > "${backup_path}/database.sql"
    fi

    # Backup files
    info "Backing up files..."
    cp -r "${UPLOADS_DIR}" "${backup_path}/"
    cp -r "${SSL_DIR}" "${backup_path}/"
    cp "${ENV_FILE}" "${backup_path}/"

    # Backup docker volumes
    info "Backing up Docker volumes..."
    docker run --rm -v ministrymate_postgres_data:/volume -v "${backup_path}:/backup" alpine tar cvf "/backup/postgres_data.tar" -C /volume ./
    docker run --rm -v ministrymate_redis_data:/volume -v "${backup_path}:/backup" alpine tar cvf "/backup/redis_data.tar" -C /volume ./

    # Create backup info file
    cat > "${backup_path}/backup_info.txt" << EOF
Backup created: $(date)
Deployment timestamp: ${backup_timestamp}
Git commit: $(git rev-parse HEAD)
Branch: $(git branch --show-current)
EOF

    # Clean old backups (keep last 7 days)
    find "${BACKUP_DIR}" -name "backup_*" -type d -mtime +7 -exec rm -rf {} \;

    log "Backup created successfully at ${backup_path}"
}

# Setup SSL certificates
setup_ssl() {
    log "Setting up SSL certificates..."

    # Check if SSL certificates exist
    if [[ ! -f "${SSL_DIR}/cert.pem" ]] || [[ ! -f "${SSL_DIR}/key.pem" ]]; then
        info "SSL certificates not found, generating new ones..."

        # Run SSL setup script
        if [[ -f "${DEPLOY_DIR}/backend/scripts/ssl-setup.sh" ]]; then
            chmod +x "${DEPLOY_DIR}/backend/scripts/ssl-setup.sh"
            sudo "${DEPLOY_DIR}/backend/scripts/ssl-setup.sh" --domain "${DOMAIN_NAME}" --email "${ADMIN_EMAIL}"
        else
            error "SSL setup script not found"
            exit 1
        fi
    else
        info "SSL certificates already exist"

        # Check if certificate is expiring soon
        if command -v openssl &> /dev/null; then
            expiration_date=$(openssl x509 -enddate -noout -in "${SSL_DIR}/cert.pem" | cut -d= -f2)
            expiration_timestamp=$(date -d "$expiration_date" +%s)
            current_timestamp=$(date +%s)
            days_remaining=$(( (expiration_timestamp - current_timestamp) / 86400 ))

            if [[ $days_remaining -lt 30 ]]; then
                warn "SSL certificate expires in $days_remaining days, renewing..."
                sudo "${DEPLOY_DIR}/backend/scripts/ssl-setup.sh" --domain "${DOMAIN_NAME}" --email "${ADMIN_EMAIL}"
            fi
        fi
    fi

    log "SSL setup complete"
}

# Run database migrations
run_migrations() {
    log "Running database migrations..."

    # Start database service
    docker-compose -f "${COMPOSE_FILE}" -f "${PRODUCTION_COMPOSE_FILE}" up -d postgres

    # Wait for database to be ready
    info "Waiting for database to be ready..."
    until docker-compose -f "${COMPOSE_FILE}" -f "${PRODUCTION_COMPOSE_FILE}" exec -T postgres pg_isready -U "${PROD_DB_USER}" -d ministrymate; do
        sleep 2
    done

    # Run migrations
    info "Running database migrations..."
    docker-compose -f "${COMPOSE_FILE}" -f "${PRODUCTION_COMPOSE_FILE}" run --rm db-migrate

    log "Database migrations complete"
}

# Build and deploy services
deploy_services() {
    log "Building and deploying services..."

    # Build images
    info "Building Docker images..."
    docker-compose -f "${COMPOSE_FILE}" -f "${PRODUCTION_COMPOSE_FILE}" build --no-cache

    # Stop existing services
    info "Stopping existing services..."
    docker-compose -f "${COMPOSE_FILE}" -f "${PRODUCTION_COMPOSE_FILE}" down

    # Start services
    info "Starting services..."
    docker-compose -f "${COMPOSE_FILE}" -f "${PRODUCTION_COMPOSE_FILE}" up -d

    log "Services deployed successfully"
}

# Setup monitoring and logging
setup_monitoring() {
    log "Setting up monitoring and logging..."

    # Setup log rotation
    sudo tee /etc/logrotate.d/ministrymate > /dev/null << EOF
${LOG_DIR}/*.log {
    daily
    missingok
    rotate 30
    compress
    delaycompress
    notifempty
    create 644 ${DEPLOY_USER} ${DEPLOY_USER}
    postrotate
        docker-compose -f ${COMPOSE_FILE} -f ${PRODUCTION_COMPOSE_FILE} exec nginx nginx -s reload
    endscript
}
EOF

    # Setup monitoring script
    cat > "${DEPLOY_DIR}/backend/scripts/monitor.sh" << 'EOF'
#!/bin/bash
# Health monitoring script

LOG_FILE="${LOG_DIR:-/opt/ministrymate/logs}/monitor.log"
HEALTH_URL="${HEALTH_URL:-http://localhost:80/api/health}"

# Logging function
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" >> "${LOG_FILE}"
}

# Check health endpoint
if curl -f "${HEALTH_URL}" > /dev/null 2>&1; then
    log "Health check passed"
    exit 0
else
    log "Health check failed"

    # Restart services if health check fails
    cd ${DEPLOY_DIR}/backend
    docker-compose -f docker-compose.yml -f docker-compose.production.yml restart

    # Wait and check again
    sleep 30
    if curl -f "${HEALTH_URL}" > /dev/null 2>&1; then
        log "Services restarted successfully"
        exit 0
    else
        log "Services failed to restart"
        exit 1
    fi
fi
EOF

    chmod +x "${DEPLOY_DIR}/backend/scripts/monitor.sh"

    # Add monitoring cron job
    (crontab -l 2>/dev/null; echo "*/5 * * * * ${DEPLOY_DIR}/backend/scripts/monitor.sh") | crontab -

    log "Monitoring setup complete"
}

# Setup security
setup_security() {
    log "Setting up security configurations..."

    # Configure firewall
    if command -v ufw &> /dev/null; then
        sudo ufw default deny incoming
        sudo ufw default allow outgoing
        sudo ufw allow ssh
        sudo ufw allow http
        sudo ufw allow https
        sudo ufw --force enable
    fi

    # Setup fail2ban
    sudo systemctl start fail2ban
    sudo systemctl enable fail2ban

    # Configure fail2ban for nginx
    sudo tee /etc/fail2ban/jail.local > /dev/null << EOF
[nginx-http-auth]
enabled = true
filter = nginx-http-auth
port = http,https
logpath = /var/log/nginx/error.log

[nginx-limit-req]
enabled = true
filter = nginx-limit-req
port = http,https
logpath = /var/log/nginx/error.log
maxretry = 10
EOF

    sudo systemctl restart fail2ban

    log "Security setup complete"
}

# Run health checks
health_checks() {
    log "Running health checks..."

    # Wait for services to start
    sleep 30

    # Check nginx
    if curl -f http://localhost:80 > /dev/null 2>&1; then
        log "Nginx health check passed"
    else
        error "Nginx health check failed"
        return 1
    fi

    # Check HTTPS
    if curl -f https://"${DOMAIN_NAME}" > /dev/null 2>&1; then
        log "HTTPS health check passed"
    else
        warn "HTTPS health check failed (may be DNS or certificate issue)"
    fi

    # Check API health
    if curl -f "${HEALTH_CHECK_URL}" > /dev/null 2>&1; then
        log "API health check passed"
    else
        error "API health check failed"
        return 1
    fi

    # Check database
    if docker-compose -f "${COMPOSE_FILE}" -f "${PRODUCTION_COMPOSE_FILE}" exec -T postgres pg_isready -U "${PROD_DB_USER}" -d ministrymate > /dev/null 2>&1; then
        log "Database health check passed"
    else
        error "Database health check failed"
        return 1
    fi

    # Check Redis
    if docker-compose -f "${COMPOSE_FILE}" -f "${PRODUCTION_COMPOSE_FILE}" exec -T redis redis-cli ping > /dev/null 2>&1; then
        log "Redis health check passed"
    else
        error "Redis health check failed"
        return 1
    fi

    # Check Celery workers
    if docker-compose -f "${COMPOSE_FILE}" -f "${PRODUCTION_COMPOSE_FILE}" exec -T celery-worker-donations celery -A app.tasks.celery:celery_app inspect ping > /dev/null 2>&1; then
        log "Celery workers health check passed"
    else
        warn "Celery workers health check failed"
    fi

    log "Health checks complete"
}

# Display deployment status
show_deployment_status() {
    echo ""
    echo -e "${GREEN}=== MinistryMate Production Deployment Complete ===${NC}"
    echo ""
    echo "Deployment Information:"
    echo "- Domain: https://${DOMAIN_NAME}"
    echo "- API URL: https://${DOMAIN_NAME}/api"
    echo "- Health Check: ${HEALTH_CHECK_URL}"
    echo "- Deploy Directory: ${DEPLOY_DIR}"
    echo "- Log Directory: ${LOG_DIR}"
    echo ""
    echo "Services Status:"
    docker-compose -f "${COMPOSE_FILE}" -f "${PRODUCTION_COMPOSE_FILE}" ps
    echo ""
    echo "Next Steps:"
    echo "1. Verify the application is accessible at https://${DOMAIN_NAME}"
    echo "2. Check the health endpoint at ${HEALTH_CHECK_URL}"
    echo "3. Monitor logs with: docker-compose -f docker-compose.yml -f docker-compose.production.yml logs -f"
    echo "4. Configure DNS if not already done"
    echo ""
    echo "Useful Commands:"
    echo "- View logs: docker-compose -f docker-compose.yml -f docker-compose.production.yml logs -f [service]"
    echo "- Restart service: docker-compose -f docker-compose.yml -f docker-compose.production.yml restart [service]"
    echo "- Stop services: docker-compose -f docker-compose.yml -f docker-compose.production.yml down"
    echo "- Update deployment: Run this script again"
    echo ""
}

# Rollback deployment
rollback_deployment() {
    warn "Rolling back deployment..."

    # Find latest backup
    local latest_backup=$(ls -t "${BACKUP_DIR}" | grep "backup_" | head -1)

    if [[ -z "${latest_backup}" ]]; then
        error "No backup found for rollback"
        exit 1
    fi

    local backup_path="${BACKUP_DIR}/${latest_backup}"

    # Stop services
    docker-compose -f "${COMPOSE_FILE}" -f "${PRODUCTION_COMPOSE_FILE}" down

    # Restore database
    if [[ -f "${backup_path}/database.sql" ]]; then
        info "Restoring database..."
        docker-compose -f "${COMPOSE_FILE}" -f "${PRODUCTION_COMPOSE_FILE}" up -d postgres
        docker-compose -f "${COMPOSE_FILE}" -f "${PRODUCTION_COMPOSE_FILE}" exec -T postgres psql -U "${PROD_DB_USER}" -d ministrymate < "${backup_path}/database.sql"
    fi

    # Restore files
    if [[ -d "${backup_path}/uploads" ]]; then
        info "Restoring files..."
        cp -r "${backup_path}/uploads/"* "${UPLOADS_DIR}/"
    fi

    if [[ -d "${backup_path}/ssl" ]]; then
        cp -r "${backup_path}/ssl/"* "${SSL_DIR}/"
    fi

    # Restore environment file
    if [[ -f "${backup_path}/.env.production" ]]; then
        cp "${backup_path}/.env.production" "${ENV_FILE}"
    fi

    # Restart services
    docker-compose -f "${COMPOSE_FILE}" -f "${PRODUCTION_COMPOSE_FILE}" up -d

    log "Rollback complete"
}

# Display help
show_help() {
    echo "MinistryMate Production Deployment Script"
    echo ""
    echo "Usage: $0 [OPTIONS]"
    echo ""
    echo "Options:"
    echo "  -d, --deploy-dir DIR     Deployment directory (default: /opt/ministrymate)"
    echo "  -u, --user USER         Deployment user (default: current user)"
    echo "  -r, --rollback          Rollback to previous deployment"
    echo "  -s, --skip-backup      Skip backup creation"
    echo "  -f, --force-env-regen   Force environment file regeneration"
    echo "  -h, --help             Show this help message"
    echo ""
    echo "Environment Variables:"
    echo "  DOMAIN_NAME            Domain name for deployment"
    echo "  REPO_URL               Git repository URL"
    echo "  REPO_BRANCH            Git branch to deploy"
    echo "  DEPLOY_USER            System user for deployment"
    echo "  DEPLOY_DIR             Deployment directory"
    echo "  JWT_SECRET_KEY         JWT secret key"
    echo "  PROD_DB_USER           Production database user"
    echo "  PROD_DB_PASSWORD       Production database password"
    echo "  SMTP_HOST              SMTP server hostname"
    echo "  SMTP_USER              SMTP username"
    echo "  SMTP_PASSWORD          SMTP password"
    echo "  STRIPE_PUBLISHABLE_KEY Stripe publishable key"
    echo "  STRIPE_SECRET_KEY      Stripe secret key"
    echo "  PAYPAL_CLIENT_ID       PayPal client ID"
    echo "  PAYPAL_CLIENT_SECRET   PayPal client secret"
    echo "  ORGANIZATION_NAME      Organization name"
    echo "  ADMIN_EMAIL            Administrator email"
    echo ""
    echo "Examples:"
    echo "  $0 --domain example.com"
    echo "  $0 --rollback"
    echo "  $0 --skip-backup"
}

# Main function
main() {
    # Parse command line arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            -d|--deploy-dir)
                DEPLOY_DIR="$2"
                shift 2
                ;;
            -u|--user)
                DEPLOY_USER="$2"
                shift 2
                ;;
            -r|--rollback)
                ROLLBACK=true
                shift
                ;;
            -s|--skip-backup)
                SKIP_BACKUP=true
                shift
                ;;
            -f|--force-env-regen)
                FORCE_ENV_REGENERATION=true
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

    # Initialize log file
    mkdir -p "${LOG_DIR}"
    touch "${LOG_DIR}/deployment.log"

    log "Starting deployment process..."

    # Check if rollback requested
    if [[ "${ROLLBACK}" == "true" ]]; then
        rollback_deployment
        exit 0
    fi

    # Execute deployment steps
    check_privileges
    create_directories
    install_dependencies
    setup_repository
    validate_environment
    setup_environment

    # Create backup unless skipped
    if [[ "${SKIP_BACKUP}" != "true" ]]; then
        create_backup
    fi

    setup_ssl
    run_migrations
    deploy_services
    setup_monitoring
    setup_security
    health_checks

    # Show deployment status
    show_deployment_status

    log "Deployment completed successfully!"
}

# Run main function
main "$@"