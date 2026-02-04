import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from apscheduler.schedulers.background import BackgroundScheduler

from src.routers.router import router as outbound_router
from src.routers.auth_router import router as auth_router
from src.routers.csv_router import router as csv_router
from src.routers.call_history import router as csv_history
from src.routers.call_scheduler import router as call_scheduler
from src.routers.vapi_webhook import router as vapi_router

from src.database.database import engine, Base
from src.utils.scheduler import scheduler, start_scheduler
# Create all tables
Base.metadata.create_all(bind=engine)

# Create scheduler
scheduler = BackgroundScheduler()

# Create FastAPI app
app = FastAPI()



@app.on_event("startup")
async def on_startup():
    start_scheduler()

# Include routers
app.include_router(outbound_router)
app.include_router(auth_router)
app.include_router(csv_router)
app.include_router(csv_history)
app.include_router(call_scheduler)
app.include_router(vapi_router)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=7304)
