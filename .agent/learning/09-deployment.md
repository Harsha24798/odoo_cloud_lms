# 09: Deployment

## Production Setup

### System Requirements

- Ubuntu 20.04+ / Debian 11+
- PostgreSQL 14+
- Python 3.10+
- Nginx
- SSL Certificate

### Installation Steps

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install dependencies
sudo apt install python3-pip postgresql nginx git -y

# Install Odoo dependencies
pip3 install -r requirements.txt

# Configure PostgreSQL
sudo -u postgres createuser -s odoo
sudo -u postgres createdb production_db
```

### Nginx Configuration

```nginx
upstream odoo {
    server 127.0.0.1:8069;
}

server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://odoo;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

### Odoo Service

```ini
[Unit]
Description=Odoo
After=network.target postgresql.service

[Service]
Type=simple
User=odoo
ExecStart=/usr/bin/python3 /opt/odoo/odoo-bin -c /etc/odoo.conf

[Install]
WantedBy=multi-user.target
```

## Security Checklist

- [ ] Enable firewall (ufw)
- [ ] Configure SSL/HTTPS
- [ ] Set strong database password
- [ ] Disable debug mode
- [ ] Enable proxy mode
- [ ] Set up backups
- [ ] Configure fail2ban

## Performance

- Database indexing
- Enable workers
- Configure memory limits
- Set up CDN for static files
- Enable gzip compression

---

**See**: [phase-12-deployment.md](../phases/phase-12-deployment.md) for complete guide
