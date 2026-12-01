@'
# AEGIS X
### Unified Cyber Defense and Security Monitoring Platform

AEGIS X is a cybersecurity monitoring platform built to manage assets, monitor their availability, detect offline events, and manage security alerts and incidents through a centralized dashboard.

## Features

- **Authentication:** Secure login and authenticated API access using JWT.
- **Asset Management:** Register and monitor assets.
- **Heartbeat Monitoring:** Track asset availability and detect missed heartbeats.
- **Security Alerts:** View alerts, update severity, and resolve alerts.
- **Incident Management:** Create incidents from alerts and update incident status.
- **Dashboard:** Centralized security monitoring interface.
- **Dark and Light Mode:** Switch between dashboard themes.
- **REST API:** FastAPI-powered backend.
- **Database:** PostgreSQL storage.
- **Local HTTPS Support:** Optional local HTTPS reverse proxy.

## Technology Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| Frontend | React, TypeScript |
| Database | PostgreSQL |
| ORM | SQLAlchemy |
| Authentication | JWT |
| Password Hashing | Argon2 |
| Frontend Build | esbuild |
| Charts | Recharts |
| Icons | Lucide React |
| Containerization | Docker Compose |

## Project Structure

```text
AEGIS-X/
â”œâ”€â”€ app/
â”‚   â”œâ”€â”€ main.py
â”‚   â”œâ”€â”€ models.py
â”‚   â”œâ”€â”€ database.py
â”‚   â”œâ”€â”€ security.py
â”‚   â”œâ”€â”€ monitoring.py
â”‚   â”œâ”€â”€ auth_routes.py
â”‚   â”œâ”€â”€ asset_routes.py
â”‚   â”œâ”€â”€ alert_routes.py
â”‚   â”œâ”€â”€ incident_routes.py
â”‚   â”œâ”€â”€ init_db.py
â”‚   â””â”€â”€ create_admin.py
â”œâ”€â”€ frontend/
â”‚   â”œâ”€â”€ public/
â”‚   â”œâ”€â”€ scripts/
â”‚   â”œâ”€â”€ src/
â”‚   â”œâ”€â”€ package.json
â”‚   â””â”€â”€ package-lock.json
â”œâ”€â”€ docker-compose.yml
â”œâ”€â”€ requirements.txt
â”œâ”€â”€ .gitignore
â””â”€â”€ Start-AEGIS-X-Local-Proxy.ps1
