from fastapi import FastAPI

from app.routes.auth import router as auth_router
from app.routes.events import router as event_router


app = FastAPI(
    title="Event Ticket Booking API",
    version="1.0.0",
)

app.include_router(auth_router)
app.include_router(event_router)


@app.get("/health")
def health_check():
    return {"status": "ok"}