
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
@'
## Project Structure

```text
AEGIS-X/
├── app/
│   ├── main.py
│   ├── models.py
│   ├── database.py
│   ├── security.py
│   ├── monitoring.py
│   ├── auth_routes.py
│   ├── asset_routes.py
│   ├── alert_routes.py
│   ├── incident_routes.py
│   ├── init_db.py
│   └── create_admin.py
├── frontend/
│   ├── public/
│   ├── scripts/
│   ├── src/
│   ├── package.json
│   └── package-lock.json
├── docker-compose.yml
├── requirements.txt
├── .gitignore
└── Start-AEGIS-X-Local-Proxy.ps1
