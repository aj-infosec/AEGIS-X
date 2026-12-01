# AEGIS X
### Unified Cyber Defense and Security Monitoring Platform

AEGIS X is a cybersecurity monitoring platform designed to manage assets, monitor availability, detect offline events, and manage security alerts and incidents through a centralized dashboard.

## Features

- **Authentication:** JWT-based authentication and protected API access.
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
| Database | PostgreSQL 17 |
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
|-- app/
|   |-- main.py
|   |-- models.py
|   |-- database.py
|   |-- security.py
|   |-- monitoring.py
|   |-- auth_routes.py
|   |-- asset_routes.py
|   |-- alert_routes.py
|   |-- incident_routes.py
|   |-- init_db.py
|   `-- create_admin.py
|-- frontend/
|   |-- public/
|   |-- scripts/
|   |-- src/
|   |-- package.json
|   `-- package-lock.json
|-- docker-compose.yml
|-- requirements.txt
|-- .gitignore
`-- Start-AEGIS-X-Local-Proxy.ps1
```

## Installation Guide (Windows)

Follow these steps to install and run AEGIS X on a Windows computer.

### 1. Prerequisites

Install the following software:

- **Git:** https://git-scm.com/downloads
- **Python:** https://www.python.org/downloads/
- **Node.js:** https://nodejs.org/
- **Docker Desktop:** https://www.docker.com/products/docker-desktop/

Docker Desktop must be running before starting the database.

### 2. Clone the Repository

Open PowerShell and run:

```powershell
git clone https://github.com/aj-infosec/AEGIS-X.git
cd AEGIS-X
```

### 3. Configure Environment Variables

Create the environment configuration file:

```powershell
notepad .env
```

Add the following configuration:

```env
DATABASE_URL=postgresql+psycopg://aegisx_user:CHANGE_ME@localhost:5432/aegisx_db
POSTGRES_PASSWORD=CHANGE_ME
JWT_SECRET_KEY=PASTE_YOUR_RANDOM_SECRET_HERE
```

Important:

- Replace `CHANGE_ME` with a strong database password.
- Use the same database password in both `DATABASE_URL` and `POSTGRES_PASSWORD`.
- Use a password containing letters and numbers to avoid URL-encoding issues.
- Replace `PASTE_YOUR_RANDOM_SECRET_HERE` with a securely generated random secret.
- Never upload your `.env` file to GitHub.

You can generate a random JWT secret using:

```powershell
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Copy the generated value into `JWT_SECRET_KEY` in `.env` and save the file.

### 4. Start PostgreSQL

Make sure Docker Desktop is running.

Run:

```powershell
docker compose up -d db
```

Check the database container:

```powershell
docker compose ps
```

Wait until the database health status is healthy before continuing.

### 5. Set Up the Python Backend

Create a virtual environment:

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

Install Python dependencies:

```powershell
python -m pip install -r requirements.txt
```

### 6. Initialize the Database

Create the database tables:

```powershell
python -m app.init_db
```

### 7. Create an Administrator Account

Run:

```powershell
python -m app.create_admin
```

Enter your administrator username, email, and password when prompted.

The administrator password must contain between 12 and 128 characters.

### 8. Start the Backend

Run:

```powershell
uvicorn app.main:app --reload --port 8001
```

Backend API:

- API: http://127.0.0.1:8001
- Swagger API documentation: http://127.0.0.1:8001/docs

Keep this PowerShell window running.

### 9. Set Up the Frontend

Open a second PowerShell window.

Navigate to the cloned project:

```powershell
cd AEGIS-X\frontend
```

Install frontend dependencies:

```powershell
npm ci
```

Start the frontend:

```powershell
npm run dev
```

Keep this window running.

If PowerShell blocks the npm command, use `npm.cmd` instead.

### 10. Open AEGIS X

Open the frontend in your browser:

http://127.0.0.1:5173

Log in using the administrator credentials created earlier.

The backend and frontend must both be running while using the application.

## Development Commands

### Backend

Activate the virtual environment from the project root:

```powershell
.\venv\Scripts\Activate.ps1
```

Start the backend:

```powershell
uvicorn app.main:app --reload --port 8001
```

### Frontend

From the `frontend` directory:

```powershell
npm run dev
```

### Frontend Type Checking

```powershell
npm run typecheck
```

### Production Frontend Build

```powershell
npm run build
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/login` | Authenticate user |
| GET | `/api/auth/me` | Get authenticated user |
| POST | `/api/assets/` | Register an asset |
| GET | `/api/assets/` | List assets |
| GET | `/api/alerts/` | List alerts |
| PATCH | `/api/alerts/{alert_id}/severity` | Update alert severity |
| PATCH | `/api/alerts/{alert_id}/resolve` | Resolve an alert |
| POST | `/api/incidents/from-alert/{alert_id}` | Create incident from alert |
| GET | `/api/incidents/` | List incidents |
| PATCH | `/api/incidents/{incident_id}/status` | Update incident status |

## Troubleshooting

**Database connection error**

- Confirm Docker Desktop is running.
- Check the database container using `docker compose ps`.
- Verify the `DATABASE_URL` and `POSTGRES_PASSWORD` values in `.env`.

**Port 5432 already in use**

- Check whether another PostgreSQL service is using port 5432.
- Stop the conflicting service or configure a different port consistently.

**Port 8001 already in use**

- Stop the other process using port 8001 before starting the backend.

**Frontend cannot connect to the backend**

- Confirm the backend is running on port 8001.
- Confirm the frontend is running on port 5173.
- Check the API endpoint configuration in the frontend.

**Python virtual environment activation blocked**

Run:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

Then activate the virtual environment again.

## Security Notes

- Never commit `.env` or real credentials.
- Use strong database and administrator passwords.
- Keep JWT secrets private.
- This project is intended for educational, development, and portfolio demonstration purposes.
- Do not expose the development server directly to the public internet.

## Local HTTPS

AEGIS X includes an optional local HTTPS reverse proxy setup for development.

Refer to `Start-AEGIS-X-Local-Proxy.ps1` for the local proxy workflow. The local HTTPS configuration requires additional machine-specific setup and is not required for the standard HTTP installation above.

## Disclaimer

AEGIS X is an educational cybersecurity project. Use it only in systems and environments where you have authorization.