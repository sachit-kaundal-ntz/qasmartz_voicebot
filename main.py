import uvicorn
from fastapi.middleware.cors import CORSMiddleware

from src.routers.router import router as outbound_router
# from src.routers.twilio_status import status

# from src.routers.web_call_test import web as web_router
from src.routers.app import app
from src.routers.auth_router import router as auth_router
from src.routers.csv_router import router as csv_router
from src.routers.call_history import router as csv_history
from src.routers.call_scheduler import router as call_scheduler

app.include_router(outbound_router)
app.include_router(auth_router)
app.include_router(csv_router)
app.include_router(csv_history)
app.include_router(call_scheduler)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers

)


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=7303)

