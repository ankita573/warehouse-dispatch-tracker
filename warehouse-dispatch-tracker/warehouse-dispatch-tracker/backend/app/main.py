from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.database import init_db
from app.routes.shipments import router as shipments_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()  # creates app.db + table + sample data on first start
    yield


app = FastAPI(
    title="Warehouse Dispatch Tracker API",
    description="Assignment ID 111 - shipment monitoring with automatic delay detection.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(shipments_router)


@app.get("/", tags=["health"])
def root():
    return {"app": "Warehouse Dispatch Tracker", "assignment_id": 111, "docs": "/docs"}
