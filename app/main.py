from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import appliance, auth, health, home, maintenance_record, manual, room,chat

app = FastAPI(
    title="HomeOps AI",
    description="A multi-agent AI platform for home asset management and maintenance.",
    version="0.1.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health.router)
app.include_router(auth.router, prefix="/api/v1")
app.include_router(home.router, prefix="/api/v1")
app.include_router(room.homes_router, prefix="/api/v1")
app.include_router(room.rooms_router, prefix="/api/v1")
app.include_router(appliance.rooms_router, prefix="/api/v1")
app.include_router(appliance.appliances_router, prefix="/api/v1")
app.include_router(maintenance_record.appliances_router, prefix="/api/v1")
app.include_router(maintenance_record.records_router, prefix="/api/v1")
app.include_router(manual.appliances_router, prefix="/api/v1")
app.include_router(manual.manuals_router, prefix="/api/v1")
app.include_router(chat.router, prefix="/api/v1")
