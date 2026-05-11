from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from ..crud import build_supplier_email_context
from ..database import get_db
from ..schemas import SupplierEmailRequest, SupplierEmailResponse


router = APIRouter(prefix="/actions", tags=["actions"])


@router.post("/supplier-email", response_model=SupplierEmailResponse)
def supplier_email(request: SupplierEmailRequest, db: Session = Depends(get_db)):
    if request.product_id is None and not request.product_name:
        raise HTTPException(status_code=400, detail="product_id veya product_name gönderilmeli")

    context = build_supplier_email_context(db, request.product_id, request.product_name)
    if not context:
        raise HTTPException(
            status_code=404,
            detail="Bu ürün için tedarik önerisi demo verilerinde bulunamadı",
        )
    return context
