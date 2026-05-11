from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..crud import get_suppliers
from ..database import get_db


router = APIRouter(prefix="/suppliers", tags=["suppliers"])


@router.get("")
def suppliers(db: Session = Depends(get_db)):
    return {"items": get_suppliers(db)}
