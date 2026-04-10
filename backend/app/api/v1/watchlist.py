from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.watchlist import WatchlistItem, WatchlistItemCreate
from app.services.watchlist import WatchlistService


router = APIRouter()


@router.get("", response_model=list[WatchlistItem])
def list_watchlist_items(db: Session = Depends(get_db)) -> list[WatchlistItem]:
    service = WatchlistService(db)
    service.seed_defaults()
    return service.list_items()


@router.post("", response_model=WatchlistItem)
def create_watchlist_item(
    payload: WatchlistItemCreate, db: Session = Depends(get_db)
) -> WatchlistItem:
    return WatchlistService(db).create_item(payload)
