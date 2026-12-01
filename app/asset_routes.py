
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.security import get_current_user, require_role

from app.database import get_db
from app.models import Asset, Alert

router = APIRouter(
    prefix="/api/assets",
    tags=["Asset Monitoring"]
)


# Register a new asset
@router.post("/")
def create_asset(
    hostname: str,
    ip_address: str,
    operating_system: str = "Unknown",
    current_user=Depends(require_role("admin")),
    db: Session = Depends(get_db)
):
    existing = db.query(Asset).filter(
        Asset.hostname == hostname
    ).first()

    if existing:
        raise HTTPException(
            status_code=409,
            detail="Asset already exists"
        )

    asset = Asset(
        hostname=hostname,
        ip_address=ip_address,
        operating_system=operating_system,
        status="unknown"
    )

    db.add(asset)
    db.commit()
    db.refresh(asset)

    return {
        "message": "Asset registered successfully",
        "asset": {
            "id": asset.id,
            "hostname": asset.hostname,
            "ip_address": asset.ip_address,
            "status": asset.status
        }
    }


# Get all assets
@router.get("/")
def get_assets(
    current_user=Depends(get_current_user),
    db: Session = Depends(get_db)
):
    assets = db.query(Asset).order_by(Asset.id.desc()).all()

    return {
        "total_assets": len(assets),
        "assets": [
            {
                "id": asset.id,
                "hostname": asset.hostname,
                "ip_address": asset.ip_address,
                "operating_system": asset.operating_system,
                "status": asset.status,
                "last_seen": asset.last_seen
            }
            for asset in assets
        ]
    }