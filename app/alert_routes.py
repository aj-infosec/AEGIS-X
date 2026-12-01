
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.security import get_current_user, require_role

from app.database import get_db
from app.models import Alert

router = APIRouter(
    prefix="/api/alerts",
    tags=["Alert Management"]
)


# Get alerts with optional filters
@router.get("/")
def get_alerts(
    status: str | None = None,
    severity: str | None = None,
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    query = db.query(Alert)

    if status:
        query = query.filter(Alert.status == status)

    if severity:
        query = query.filter(Alert.severity == severity)

    alerts = query.order_by(
        Alert.created_at.desc()
    ).all()

    return {
        "total_alerts": len(alerts),
        "filters": {
            "status": status,
            "severity": severity
        },
        "alerts": [
            {
                "id": alert.id,
                "asset_id": alert.asset_id,
                "title": alert.title,
                "description": alert.description,
                "severity": alert.severity,
                "status": alert.status,
                "created_at": alert.created_at,
                "resolved_at": alert.resolved_at
            }
            for alert in alerts
        ]
    }


# Update alert severity
@router.patch("/{alert_id}/severity")
def update_alert_severity(
    alert_id: int,
    severity: str,
    current_user=Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    allowed_severities = [
        "low", "medium", "high", "critical"
    ]

    if severity not in allowed_severities:
        raise HTTPException(
            status_code=400,
            detail="Invalid severity"
        )

    alert = db.query(Alert).filter(
        Alert.id == alert_id
    ).first()

    if not alert:
        raise HTTPException(
            status_code=404,
            detail="Alert not found"
        )

    alert.severity = severity
    db.commit()
    db.refresh(alert)

    return {
        "message": "Alert severity updated",
        "alert_id": alert.id,
        "severity": alert.severity
    }


# Manually resolve an alert
@router.patch("/{alert_id}/resolve")
def resolve_alert(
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

    alert.status = "resolved"
    alert.resolved_at = datetime.now(timezone.utc)

    db.commit()
    db.refresh(alert)

    return {
        "message": "Alert resolved successfully",
        "alert_id": alert.id,
        "status": alert.status,
        "resolved_at": alert.resolved_at
    }
