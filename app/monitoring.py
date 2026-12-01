import asyncio
from datetime import datetime, timezone, timedelta

from app.database import SessionLocal
from app.models import Asset, Alert


async def monitor_assets():

    while True:
        db = SessionLocal()

        try:
            timeout = datetime.now(timezone.utc) - timedelta(
                seconds=30
            )

            stale_assets = db.query(Asset).filter(
                Asset.status == "online",
                Asset.last_seen < timeout
            ).all()

            for asset in stale_assets:

                asset.status = "offline"

                alert = Alert(
                    asset_id=asset.id,
                    title="Asset Offline",
                    description=(
                        f"Asset {asset.hostname} stopped sending heartbeats."
                    ),
                    severity="medium",
                    status="open"
                )

                db.add(alert)

                print(
                    f"AEGIS X ALERT: {asset.hostname} is offline!"
                )

            if stale_assets:
                db.commit()

        except Exception as error:
            db.rollback()
            print("Asset monitoring error:", error)

        finally:
            db.close()

        await asyncio.sleep(10)