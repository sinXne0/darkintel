from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.monitoring_profile import (
    MonitoringProfile,
    MonitoringProfileCreate,
    MonitoringProfileUpdate,
)
from app.services.monitoring_profiles import MonitoringProfileService


router = APIRouter()


@router.get("", response_model=list[MonitoringProfile])
def list_monitoring_profiles(db: Session = Depends(get_db)) -> list[MonitoringProfile]:
    return MonitoringProfileService(db).list_profiles()


@router.post("", response_model=MonitoringProfile)
def create_monitoring_profile(
    payload: MonitoringProfileCreate, db: Session = Depends(get_db)
) -> MonitoringProfile:
    return MonitoringProfileService(db).create_profile(payload)


@router.patch("/{profile_id}", response_model=MonitoringProfile)
def update_monitoring_profile(
    profile_id: str, payload: MonitoringProfileUpdate, db: Session = Depends(get_db)
) -> MonitoringProfile:
    return MonitoringProfileService(db).update_profile(profile_id, payload)
