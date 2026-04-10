from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.actor_profile import ActorProfile
from app.services.actors import ActorProfileService


router = APIRouter()


@router.get(
    "",
    response_model=list[ActorProfile],
    summary="List actor profiles",
    description="Aggregate repeated actor-facing artifacts such as onion addresses, Telegram handles, wallets, and PGP fingerprints into analyst-ready entity views.",
)
def list_actor_profiles(db: Session = Depends(get_db)) -> list[ActorProfile]:
    return ActorProfileService(db).list_profiles()
