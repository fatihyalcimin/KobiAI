from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import Base, engine
from .routers import actions, chat, dashboard, inventory, orders, shipments, suppliers


Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="KobiPilot API",
    description="KOBİ ve kooperatifler için demo operasyon asistanı API'si",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_origin_regex=r"http://(localhost|127\.0\.0\.1):\d+",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health_check():
    return {"status": "ok", "service": "KobiPilot API"}


app.include_router(chat.router)
app.include_router(dashboard.router)
app.include_router(orders.router)
app.include_router(inventory.router)
app.include_router(shipments.router)
app.include_router(actions.router)
app.include_router(suppliers.router)
