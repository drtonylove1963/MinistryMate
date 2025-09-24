# MinistryMate Production Deployment Guide

This guide provides comprehensive instructions for deploying MinistryMate in a production environment using Docker containers with SSL/HTTPS support, Celery workers for background task processing, and comprehensive monitoring.

## Table of Contents

- [Prerequisites](#prerequisites)
- [Environment Configuration](#environment-configuration)
- [SSL/HTTPS Setup](#sslhttps-setup)
- [Deployment Process](#deployment-process)
- [Service Management](#service-management)
- [Monitoring and Logging](#monitoring-and-logging)
- [Backup and Recovery](#backup-and-recovery)
- [Security Configuration](#security-configuration)
- [Troubleshooting](#troubleshooting)
- [Maintenance Procedures](#maintenance-procedures)

## Prerequisites

### System Requirements

- **Operating System**: Ubuntu 20.04 LTS or later, CentOS 8, or RHEL 8
- **RAM**: Minimum 8GB, recommended 16GB or more
- **CPU**: Minimum 4 cores, recommended 8 cores or more
- **Storage**: Minimum 50GB free disk space, SSD recommended
- **Network**: Stable internet connection with static IP address

### Software Dependencies

The deployment script automatically installs:
- Docker and Docker Compose
- Nginx web server
- Let's Encrypt Certbot
- SSL/TLS certificates
- Monitoring tools (optional)
- Security tools (fail2ban, UFW)

### Domain and DNS Configuration

1. **Domain Name**: Purchase a domain name (e.g., `your-church.org`)
2. **DNS Records**: Configure the following DNS records:
   ```
   A Record: @ -> YOUR_SERVER_IP
   A Record: www -> YOUR_SERVER_IP
   CNAME Record: api -> YOUR_DOMAIN
   ```
3. **Email**: Set up email forwarding or professional email service

## Environment Configuration

### Required Environment Variables

Create a `.env.production` file with the following variables:

```bash
# Domain Configuration
DOMAIN_NAME=your-church.org
ALLOWED_HOSTS=your-church.org,www.your-church.org,api.your-church.org

# Security
JWT_SECRET_KEY=your-very-secure-jwt-secret-key-here

# Database Configuration
PROD_DB_USER=ministrymate_prod
PROD_DB_PASSWORD=secure-database-password-here
PROD_DB_SUPERUSER=postgres
PROD_DB_SUPERPASS=secure-superuser-password-here

# Redis Configuration
REDIS_PASSWORD=secure-redis-password-here

# Email Configuration
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM=no-reply@your-church.org

# Payment Processing
STRIPE_PUBLISHABLE_KEY=pk_live_your_stripe_publishable_key
STRIPE_SECRET_KEY=sk_live_your_stripe_secret_key
STRIPE_WEBHOOK_SECRET=whsec_your_webhook_secret
PAYPAL_CLIENT_ID=your_paypal_client_id
PAYPAL_CLIENT_SECRET=your_paypal_client_secret

# Organization Information
ORGANIZATION_NAME=Your Church Name
ORGANIZATION_ADDRESS=123 Church Street, City, State 12345
ORGANIZATION_PHONE=+1 (555) 123-4567
ORGANIZATION_EMAIL=info@your-church.org
SIGNATURE_NAME=Church Administrator
SIGNATURE_TITLE=Administrator
ADMIN_EMAIL=admin@your-church.org
```

### Environment File Template

Use the provided `.env.production` template as a starting point:

```bash
cp .env.production .env
# Edit .env with your specific configuration
```

## SSL/HTTPS Setup

### Automatic SSL Setup

The deployment script includes automatic SSL certificate generation using Let's Encrypt:

```bash
# Run SSL setup script
sudo ./scripts/ssl-setup.sh --domain your-church.org --email admin@your-church.org
```

### Manual SSL Setup

If you prefer to use your own SSL certificates:

1. **Create SSL directory**:
   ```bash
   sudo mkdir -p ./ssl
   sudo chown $USER:$USER ./ssl
   chmod 700 ./ssl
   ```

2. **Copy certificates**:
   ```bash
   cp your-cert.pem ./ssl/cert.pem
   cp your-private-key.pem ./ssl/key.pem
   chmod 600 ./ssl/*
   ```

3. **Update nginx configuration** (if needed):
   ```bash
   # The default configuration in nginx.conf supports SSL
   # Modify paths if your certificates are in different locations
   ```

### SSL Certificate Renewal

SSL certificates are automatically renewed via cron job. To manually renew:

```bash
# Check certificate status
openssl x509 -enddate -noout -in ./ssl/cert.pem

# Manual renewal
sudo certbot renew --dry-run  # Test renewal
sudo certbot renew             # Actual renewal
```

## Deployment Process

### Quick Start Deployment

1. **Clone repository**:
   ```bash
   git clone https://github.com/your-org/ministrymate.git
   cd ministrymate/backend
   ```

2. **Set environment variables**:
   ```bash
   export DOMAIN_NAME=your-church.org
   export JWT_SECRET_KEY=your-very-secure-jwt-secret-key-here
   export PROD_DB_USER=ministrymate_prod
   export PROD_DB_PASSWORD=secure-database-password-here
   # ... set all required variables
   ```

3. **Run deployment script**:
   ```bash
   sudo ./scripts/production-deploy.sh
   ```

### Manual Deployment Steps

If you prefer manual deployment:

1. **System preparation**:
   ```bash
   sudo apt update && sudo apt upgrade -y
   sudo apt install -y docker.io docker-compose curl git nginx certbot
   sudo systemctl start docker
   sudo systemctl enable docker
   sudo usermod -aG docker $USER
   ```

2. **Create directories**:
   ```bash
   sudo mkdir -p /opt/ministrymate/{backups,logs,ssl,uploads/{receipts,documents}}
   sudo chown -R $USER:$USER /opt/ministrymate
   ```

3. **Setup repository**:
   ```bash
   sudo git clone https://github.com/your-org/ministrymate.git /opt/ministrymate
   cd /opt/ministrymate/backend
   ```

4. **Environment configuration**:
   ```bash
   cp .env.production .env
   # Edit .env with your configuration
   ```

5. **SSL setup**:
   ```bash
   sudo ./scripts/ssl-setup.sh --domain $DOMAIN_NAME --email $ADMIN_EMAIL
   ```

6. **Start services**:
   ```bash
   docker-compose -f docker-compose.yml -f docker-compose.production.yml up -d
   ```

### Deployment with Custom Settings

For custom deployment locations or configurations:

```bash
# Custom deployment directory
sudo ./scripts/production-deploy.sh --deploy-dir /custom/path --user custom-user

# Skip backup creation
sudo ./scripts/production-deploy.sh --skip-backup

# Rollback to previous deployment
sudo ./scripts/production-deploy.sh --rollback
```

## Service Management

### Service Status

```bash
# View all services
docker-compose -f docker-compose.yml -f docker-compose.production.yml ps

# View specific service
docker-compose -f docker-compose.yml -f docker-compose.production.yml ps api
```

### Service Control

```bash
# Start all services
docker-compose -f docker-compose.yml -f docker-compose.production.yml up -d

# Stop all services
docker-compose -f docker-compose.yml -f docker-compose.production.yml down

# Restart specific service
docker-compose -f docker-compose.yml -f docker-compose.production.yml restart api

# Restart all services
docker-compose -f docker-compose.yml -f docker-compose.production.yml restart

# Scale services
docker-compose -f docker-compose.yml -f docker-compose.production.yml up -d --scale celery-worker-donations=3
```

### Health Checks

```bash
# Overall health check
curl http://localhost/api/health

# Database health check
curl http://localhost/api/health/db

# Individual service health
docker-compose -f docker-compose.yml -f docker-compose.production.yml exec postgres pg_isready -U ministrymate_prod
```

### Log Management

```bash
# View all logs
docker-compose -f docker-compose.yml -f docker-compose.production.yml logs -f

# View specific service logs
docker-compose -f docker-compose.yml -f docker-compose.production.yml logs -f api

# View logs from specific time
docker-compose -f docker-compose.yml -f docker-compose.production.yml logs --since 1h api

# Tail logs with filtering
docker-compose -f docker-compose.yml -f docker-compose.production.yml logs -f api | grep ERROR
```

## Monitoring and Logging

### System Monitoring

The production deployment includes comprehensive monitoring:

1. **Application Logs**:
   - Located in `./logs/` directory
   - Structured logging with timestamps
   - Automatic log rotation

2. **Service Health Monitoring**:
   - Health check endpoints
   - Automatic service restart on failure
   - Monitoring script running every 5 minutes

3. **Resource Monitoring** (Optional):
   ```bash
   # Enable monitoring services
   docker-compose -f docker-compose.yml -f docker-compose.production.yml --profile monitoring up -d

   # Access Prometheus dashboard
   http://your-server:9090

   # Access Grafana dashboard
   http://your-server:3000 (admin: admin)
   ```

### Log Configuration

Logs are configured with automatic rotation:

```bash
# View log rotation configuration
cat /etc/logrotate.d/ministrymate

# Force log rotation
sudo logrotate -f /etc/logrotate.d/ministrymate
```

### Performance Monitoring

Monitor system resources:

```bash
# Docker resource usage
docker stats

# System resource usage
htop
df -h
free -h

# Application performance
curl http://localhost/api/health/performance
```

## Backup and Recovery

### Automated Backups

The system automatically creates backups during deployment:

1. **Database Backups**: SQL dumps stored in `./backups/`
2. **File Backups**: Uploads and SSL certificates
3. **Configuration Backups**: Environment files and configurations

### Manual Backup

```bash
# Create manual backup
./scripts/backup.sh

# Backup specific components
docker-compose exec postgres pg_dump -U ministrymate_prod ministrymate > ./backups/manual_$(date +%Y%m%d_%H%M%S).sql
```

### Recovery Process

1. **Stop services**:
   ```bash
   docker-compose -f docker-compose.yml -f docker-compose.production.yml down
   ```

2. **Restore from backup**:
   ```bash
   # Find latest backup
   ls -la ./backups/

   # Restore database
   docker-compose -f docker-compose.yml -f docker-compose.production.yml up -d postgres
   docker-compose exec -T postgres psql -U ministrymate_prod ministrymate < ./backups/backup_YYYYMMDD_HHMMSS/database.sql
   ```

3. **Restart services**:
   ```bash
   docker-compose -f docker-compose.yml -f docker-compose.production.yml up -d
   ```

### Backup Retention

- **Daily Backups**: Keep for 7 days
- **Weekly Backups**: Keep for 4 weeks
- **Monthly Backups**: Keep for 12 months

## Security Configuration

### Firewall Configuration

```bash
# Check firewall status
sudo ufw status

# View firewall rules
sudo ufw show added

# Add custom rules
sudo ufw allow from 192.168.1.0/24 to any port 22
```

### SSL/TLS Security

The nginx configuration includes:
- TLS 1.2 and 1.3 support
- Strong cipher suites
- HSTS headers
- Certificate transparency
- OCSP stapling

### Application Security

1. **Environment Variables**: Sensitive data stored in environment files
2. **Database Security**: Encrypted connections, strong passwords
3. **API Security**: JWT tokens, rate limiting, CORS protection
4. **File Upload Security**: File type validation, size limits

### Intrusion Prevention

Fail2ban configuration protects against:
- Brute force attacks
- DDoS attempts
- Malicious bot traffic

```bash
# Check fail2ban status
sudo fail2ban-client status

# View jail status
sudo fail2ban-client status nginx-http-auth
```

### Security Best Practices

1. **Regular Updates**:
   ```bash
   sudo apt update && sudo apt upgrade -y
   docker-compose pull
   docker-compose -f docker-compose.yml -f docker-compose.production.yml up -d
   ```

2. **Security Audits**:
   ```bash
   # Check for vulnerabilities
   sudo lynis audit system

   # Scan for malware
   sudo clamscan -r /opt/ministrymate
   ```

3. **Access Control**:
   ```bash
   # Review user access
   sudo less /etc/passwd
   sudo less /etc/group
   ```

## Troubleshooting

### Common Issues

#### Service Won't Start

```bash
# Check service status
docker-compose -f docker-compose.yml -f docker-compose.production.yml ps

# Check logs
docker-compose -f docker-compose.yml -f docker-compose.production.yml logs api

# Check resource usage
docker stats
```

#### SSL Certificate Issues

```bash
# Check certificate status
openssl x509 -enddate -noout -in ./ssl/cert.pem

# Test SSL configuration
openssl s_client -connect your-domain:443 -servername your-domain

# Renew certificate
sudo certbot renew
```

#### Database Connection Issues

```bash
# Check database connectivity
docker-compose exec postgres pg_isready -U ministrymate_prod

# Check database logs
docker-compose logs postgres

# Test connection
docker-compose exec postgres psql -U ministrymate_prod -d ministrymate -c "SELECT 1;"
```

#### Performance Issues

```bash
# Check system resources
htop
df -h
free -h

# Check Docker resource usage
docker stats

# Check application performance
curl -w "@curl-format.txt" -o /dev/null -s http://localhost/api/health
```

### Debug Mode

Enable debug logging for troubleshooting:

```bash
# Set debug mode in environment
export DEBUG=true
export LOG_LEVEL=DEBUG

# Restart services
docker-compose -f docker-compose.yml -f docker-compose.production.yml restart api
```

### Health Check Commands

```bash
# Overall health
curl http://localhost/api/health

# Database health
curl http://localhost/api/health/db

# Redis health
docker-compose exec redis redis-cli ping

# Celery worker health
docker-compose exec celery-worker-donations celery -A app.tasks.celery:celery_app inspect ping
```

## Maintenance Procedures

### Regular Maintenance Tasks

1. **Daily**:
   - Check service status
   - Review error logs
   - Monitor resource usage

2. **Weekly**:
   - Apply security updates
   - Clean up old logs
   - Verify backup integrity

3. **Monthly**:
   - Review performance metrics
   - Update SSL certificates
   - Audit user access

### System Updates

```bash
# Update system packages
sudo apt update && sudo apt upgrade -y

# Update Docker images
docker-compose -f docker-compose.yml -f docker-compose.production.yml pull

# Restart services with updated images
docker-compose -f docker-compose.yml -f docker-compose.production.yml up -d
```

### Log Management

```bash
# Clean old logs
find ./logs -name "*.log" -mtime +30 -delete

# Compress old logs
find ./logs -name "*.log" -mtime +7 -exec gzip {} \;

# Check log sizes
du -sh ./logs/*
```

### Database Maintenance

```bash
# Database vacuum
docker-compose exec postgres vacuumdb -U ministrymate_prod -d ministrymate --analyze --full

# Database reindex
docker-compose exec postgres reindexdb -U ministrymate_prod -d ministrymate

# Update statistics
docker-compose exec postgres psql -U ministrymate_prod -d ministrymate -c "ANALYZE;"
```

### Performance Optimization

```bash
# Clear Redis cache
docker-compose exec redis redis-cli FLUSHDB

# Clear application cache
docker-compose restart redis

# Optimize database
docker-compose exec postgres psql -U ministrymate_prod -d ministrymate -c "VACUUM ANALYZE;"
```

## Support and Documentation

### Getting Help

1. **Documentation**: Check the project README and wiki
2. **Issues**: Report bugs on GitHub issues
3. **Community**: Join our community forums
4. **Support**: Contact support team for production issues

### Contributing

To contribute to the project:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

### License

This project is licensed under the MIT License. See the LICENSE file for details.

### Version History

- **v1.0.0**: Initial production deployment setup
- **v1.1.0**: Added monitoring and enhanced security
- **v1.2.0**: Improved backup and recovery procedures

---

For additional information and support, please visit our [documentation website](https://docs.ministrymate.com) or contact our support team at support@ministrymate.com.