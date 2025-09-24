#!/bin/bash

# Nginx entrypoint script that handles environment variable substitution
set -e

# Substitute environment variables in nginx.conf
echo "Substituting environment variables in nginx.conf..."
envsubst '${DOMAIN_NAME} ${ALT_DOMAINS}' < /etc/nginx/nginx.conf.template > /etc/nginx/nginx.conf

# Start nginx
echo "Starting nginx..."
exec nginx -g 'daemon off;'