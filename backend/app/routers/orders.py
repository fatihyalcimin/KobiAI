from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..crud import get_order_detail, get_orders
from ..database import get_db


router = APIRouter(prefix="/orders", tags=["orders"])


@router.get("")
def orders(db: Session = Depends(get_db)):
    return {"items": get_orders(db)}


@router.get("/{order_id}")
def order_detail(order_id: int, db: Session = Depends(get_db)):
    order = get_order_detail(db, order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Sipariş demo verilerinde bulunamadı")
    return order
