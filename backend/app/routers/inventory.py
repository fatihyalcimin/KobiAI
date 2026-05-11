from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..crud import get_critical_inventory, get_inventory
from ..database import get_db


router = APIRouter(prefix="/inventory", tags=["inventory"])


@router.get("")
def inventory(db: Session = Depends(get_db)):
    return {"items": get_inventory(db)}


@router.get("/critical")
def critical_inventory(db: Session = Depends(get_db)):
    return {"items": get_critical_inventory(db)}
