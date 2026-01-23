# Deployment Checklist

## Pre-Deployment Preparation

### 1. Code Review

- [ ] All code follows Odoo conventions
- [ ] No debug statements or print functions
- [ ] No hardcoded credentials or sensitive data
- [ ] All TODOs resolved or documented
- [ ] Code commented appropriately
- [ ] No unused imports or dead code

### 2. Testing Complete

- [ ] All unit tests pass
- [ ] Integration tests successful
- [ ] User acceptance testing complete
- [ ] Performance testing satisfactory
- [ ] Security testing passed
- [ ] Browser compatibility verified

### 3. Documentation

- [ ] Technical documentation complete
- [ ] User manual written
- [ ] API documentation updated
- [ ] README file current
- [ ] CHANGELOG updated
- [ ] Known issues documented

### 4. Database Preparation

- [ ] Database backup created
- [ ] Migration scripts tested
- [ ] Demo data removed (if production)
- [ ] Database optimized (VACUUM ANALYZE)
- [ ] Indexes created
- [ ] Constraints verified

## Server Setup

### 5. System Requirements

- [ ] Ubuntu 20.04+ / Debian 11+ installed
- [ ] Python 3.10+ installed
- [ ] PostgreSQL 14+ installed
- [ ] Required system packages installed
- [ ] Sufficient disk space (20GB+ recommended)
- [ ] Adequate RAM (4GB+ recommended)
- [ ] CPU resources sufficient

### 6. Install Dependencies

```bash
# System packages
sudo apt update
sudo apt install -y python3-pip python3-dev libpq-dev \
    postgresql postgresql-contrib nginx git build-essential \
    libssl-dev libffi-dev libxml2-dev libxslt1-dev \
    libjpeg-dev zlib1g-dev libsasl2-dev libldap2-dev

# Python packages
pip3 install -r requirements.txt
```

- [ ] All Python dependencies installed
- [ ] wkhtmltopdf installed (for PDF reports)
- [ ] Node.js installed (if needed)

### 7. User Setup

```bash
# Create odoo user
sudo useradd -m -d /opt/odoo -U -r -s /bin/bash odoo

# Set permissions
sudo chown -R odoo:odoo /opt/odoo
```

- [ ] Odoo system user created
- [ ] Proper permissions set
- [ ] SSH access configured (if needed)

## Odoo Installation

### 8. Odoo Files

```bash
# Clone Odoo
cd /opt/odoo
sudo -u odoo git clone https://github.com/odoo/odoo.git --depth 1 --branch 17.0 odoo17

# Copy custom addons
sudo cp -r /path/to/custom_addons /opt/odoo/
```

- [ ] Odoo source code installed
- [ ] Custom addons copied
- [ ] File permissions correct
- [ ] Directory structure proper

### 9. Configuration File

**File**: `/etc/odoo.conf`

```ini
[options]
# Server
admin_passwd = STRONG_RANDOM_PASSWORD
db_host = localhost
db_port = 5432
db_user = odoo
db_password = SECURE_DATABASE_PASSWORD
dbfilter = ^production_db$

# Addons
addons_path = /opt/odoo/odoo17/addons,/opt/odoo/custom_addons

# Server config
xmlrpc_port = 8069
longpolling_port = 8072

# Workers (CPU cores * 2 + 1)
workers = 5
max_cron_threads = 2

# Memory limits
limit_memory_hard = 2684354560
limit_memory_soft = 2147483648

# Time limits
limit_time_cpu = 600
limit_time_real = 1200

# Log
logfile = /var/log/odoo/odoo.log
log_level = warn

# Security
proxy_mode = True
list_db = False
```

- [ ] Configuration file created
- [ ] Strong passwords set
- [ ] Database name configured
- [ ] Workers configured appropriately
- [ ] Memory limits set
- [ ] Logging configured

### 10. Database Setup

```bash
# Create PostgreSQL user
sudo -u postgres createuser -s odoo

# Set password
sudo -u postgres psql
ALTER USER odoo WITH PASSWORD 'SECURE_PASSWORD';
\q

# Create database
sudo -u postgres createdb -O odoo production_db
```

- [ ] PostgreSQL user created
- [ ] Strong password set
- [ ] Production database created
- [ ] Proper ownership assigned

## Web Server Setup

### 11. Nginx Configuration

**File**: `/etc/nginx/sites-available/odoo`

```nginx
# Upstream
upstream odoo {
    server 127.0.0.1:8069;
}

upstream odoochat {
    server 127.0.0.1:8072;
}

# HTTP -> HTTPS redirect
server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

# HTTPS server
server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    # SSL certificates
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;

    # SSL configuration
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers HIGH:!aNULL:!MD5;
    ssl_prefer_server_ciphers on;

    # Logging
    access_log /var/log/nginx/odoo-access.log;
    error_log /var/log/nginx/odoo-error.log;

    # Proxy settings
    proxy_read_timeout 720s;
    proxy_connect_timeout 720s;
    proxy_send_timeout 720s;
    proxy_set_header X-Forwarded-Host $host;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Forwarded-Proto $scheme;
    proxy_set_header X-Real-IP $remote_addr;

    # Request limits
    client_max_body_size 100M;

    # Static files
    location ~* /web/static/ {
        proxy_cache_valid 200 90m;
        proxy_buffering on;
        expires 864000;
        proxy_pass http://odoo;
    }

    # Longpolling
    location /longpolling {
        proxy_pass http://odoochat;
    }

    # Main location
    location / {
        proxy_redirect off;
        proxy_pass http://odoo;
    }

    # Gzip
    gzip on;
    gzip_types text/css text/less text/plain text/xml application/xml application/json application/javascript;
}
```

- [ ] Nginx installed
- [ ] Configuration file created
- [ ] SSL certificates obtained
- [ ] Site enabled
- [ ] Nginx restarted

### 12. SSL Certificate

```bash
# Install certbot
sudo apt install certbot python3-certbot-nginx

# Obtain certificate
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com
```

- [ ] Certbot installed
- [ ] SSL certificate obtained
- [ ] Auto-renewal configured
- [ ] HTTPS working

## Systemd Service

### 13. Odoo Service

**File**: `/etc/systemd/system/odoo.service`

```ini
[Unit]
Description=Odoo 17
Documentation=https://www.odoo.com
After=network.target postgresql.service

[Service]
Type=simple
User=odoo
Group=odoo
ExecStart=/usr/bin/python3 /opt/odoo/odoo17/odoo-bin -c /etc/odoo.conf
WorkingDirectory=/opt/odoo/odoo17
StandardOutput=journal+console
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
```

```bash
# Enable and start service
sudo systemctl daemon-reload
sudo systemctl enable odoo
sudo systemctl start odoo
```

- [ ] Service file created
- [ ] Service enabled
- [ ] Service started successfully
- [ ] Service logs checked

## Security Hardening

### 14. Firewall

```bash
# Enable UFW
sudo ufw allow ssh
sudo ufw allow http
sudo ufw allow https
sudo ufw enable

# Block direct access to Odoo
sudo ufw deny 8069
```

- [ ] Firewall enabled
- [ ] Only necessary ports open
- [ ] Direct Odoo access blocked
- [ ] SSH access secured

### 15. PostgreSQL Security

```bash
# Edit postgresql.conf
sudo nano /etc/postgresql/14/main/postgresql.conf

# Set: listen_addresses = 'localhost'

# Restart PostgreSQL
sudo systemctl restart postgresql
```

- [ ] PostgreSQL listening on localhost only
- [ ] Strong password set
- [ ] Unnecessary users removed
- [ ] Regular backups configured

### 16. Application Security

- [ ] Debug mode disabled (`odoo.conf`)
- [ ] Admin password changed
- [ ] Database listing disabled (`list_db = False`)
- [ ] Database filter set (`dbfilter`)
- [ ] Proxy mode enabled
- [ ] Regular security updates scheduled

## Monitoring & Maintenance

### 17. Logging

```bash
# Create log directory
sudo mkdir -p /var/log/odoo
sudo chown odoo:odoo /var/log/odoo

# Logrotate configuration
sudo nano /etc/logrotate.d/odoo
```

**File**: `/etc/logrotate.d/odoo`

```
/var/log/odoo/*.log {
    daily
    rotate 14
    compress
    delaycompress
    missingok
    notifempty
    create 0640 odoo odoo
}
```

- [ ] Log directory created
- [ ] Logrotate configured
- [ ] Logs accessible
- [ ] Log monitoring set up

### 18. Backup System

```bash
# Create backup script
sudo nano /opt/odoo/backup.sh
```

```bash
#!/bin/bash
BACKUP_DIR="/opt/odoo/backups"
DATE=$(date +%Y%m%d_%H%M%S)

# Database backup
pg_dump -U odoo production_db | gzip > $BACKUP_DIR/db_$DATE.sql.gz

# Filestore backup
tar -czf $BACKUP_DIR/filestore_$DATE.tar.gz /opt/odoo/.local/share/Odoo/filestore/

# Keep only last 7 days
find $BACKUP_DIR -type f -mtime +7 -delete
```

```bash
# Make executable
sudo chmod +x /opt/odoo/backup.sh

# Add to crontab
sudo crontab -e
# Add: 0 2 * * * /opt/odoo/backup.sh
```

- [ ] Backup script created
- [ ] Automated backups scheduled
- [ ] Backup restoration tested
- [ ] Off-site backups configured

### 19. Monitoring

- [ ] Server monitoring tool installed (e.g., Netdata, Prometheus)
- [ ] Disk space monitoring
- [ ] Memory usage monitoring
- [ ] CPU usage monitoring
- [ ] Database performance monitoring
- [ ] Uptime monitoring
- [ ] Alerting configured

## Post-Deployment

### 20. Verification

- [ ] Website accessible via domain
- [ ] HTTPS working correctly
- [ ] Login functionality works
- [ ] All modules loaded
- [ ] Data displays correctly
- [ ] Forms submit successfully
- [ ] Reports generate
- [ ] Email notifications working
- [ ] Scheduled actions running
- [ ] Performance acceptable

### 21. User Training

- [ ] Admin users trained
- [ ] End users trained
- [ ] Documentation distributed
- [ ] Support channel established

### 22. Handover

- [ ] Credentials documented securely
- [ ] Access instructions provided
- [ ] Support contact information shared
- [ ] Maintenance schedule agreed

---

## Deployment Complete! 🎉

**Deployment Date**: ******\_\_\_******  
**Deployed By**: ******\_\_\_******  
**Production URL**: ******\_\_\_******  
**Database Name**: ******\_\_\_******

**Notes**:

- Remember to keep all passwords secure
- Schedule regular maintenance windows
- Monitor logs for first few days
- Be ready for quick rollback if needed
