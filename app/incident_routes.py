
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.security import get_current_user, require_role

from app.database import get_db
from app.models import Alert, Incident

router = APIRouter(
    prefix="/api/incidents",
    tags=["Incident Management"]
)


# Create an incident from an alert
@router.post("/from-alert/{alert_id}")
def create_incident_from_alert(
    alert_id: int,
    current_user=Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    alert = db.query(Alert).filter(
        Alert.id == alert_id
    ).first()

    if not alert:
        raise HTTPException(
            status_code=404,
            detail="Alert not found"
        )

    existing = db.query(Incident).filter(
        Incident.alert_id == alert_id
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Incident already exists for this alert"
        )

    incident = Incident(
        alert_id=alert.id,
        title=alert.title,
        description=alert.description,
        severity=alert.severity,
        status="open"
    )

    db.add(incident)
    db.commit()
    db.refresh(incident)

    return {
        "message": "Incident created successfully",
        "incident": {
            "id": incident.id,
            "alert_id": incident.alert_id,
            "title": incident.title,
            "severity": incident.severity,
            "status": incident.status
        }
    }


# Get all incidents
@router.get("/")
def get_incidents(
    status: str | None = None,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Incident)

    if status:
        query = query.filter(
            Incident.status == status
        )

    incidents = query.order_by(
        Incident.created_at.desc()
    ).all()

    return {
        "total_incidents": len(incidents),
        "incidents": [
            {
                "id": incident.id,
                "alert_id": incident.alert_id,
                "title": incident.title,
                "description": incident.description,
                "severity": incident.severity,
                "status": incident.status,
                "created_at": incident.created_at,
                "resolved_at": incident.resolved_at
            }
            for incident in incidents
        ]
    }


# Update incident status
@router.patch("/{incident_id}/status")
def update_incident_status(
    incident_id: int,
    status: str,
    current_user=Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    allowed_statuses = [
        "open", "investigating", "resolved"
    ]

    if status not in allowed_statuses:
        raise HTTPException(
            status_code=400,
            detail="Invalid incident status"
        )

    incident = db.query(Incident).filter(
        Incident.id == incident_id
    ).first()

    if not incident:
        raise HTTPException(
            status_code=404,
            detail="Incident not found"
        )

    incident.status = status

    if status == "resolved":
        incident.resolved_at = datetime.now(timezone.utc)
    else:
        incident.resolved_at = None

    db.commit()
    db.refresh(incident)

    return {
        "message": "Incident status updated successfully",
        "incident_id": incident.id,
        "status": incident.status,
        "resolved_at": incident.resolved_at
    }
