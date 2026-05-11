from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..crud import get_delayed_shipments, get_shipments
from ..database import get_db


router = APIRouter(prefix="/shipments", tags=["shipments"])


@router.get("")
def shipments(db: Session = Depends(get_db)):
    return {"items": get_shipments(db)}


@router.get("/delayed")
def delayed_shipments(db: Session = Depends(get_db)):
    return {"items": get_delayed_shipments(db)}
