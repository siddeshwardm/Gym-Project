from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio

from app.core.config import settings
from app.core.database import close_database, get_database
from app.core.database_indexes import create_indexes
from app.routers import (
    auth, attendance, membership, dashboard, qr_code,
    workout_library, progress_new, member_workout, reports, classes,bookings,availability,
    payments, messages, notifications, challenges, weight_log

)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Starting Gym Management System...")

    async def init_db_background():
        try:
            db = await get_database()
            await create_indexes(db)
            print("Database initialized")
        except Exception as e:
            print(f"Database init skipped: {e}")

    db_init_task = asyncio.create_task(init_db_background())

    yield

    # Shutdown
    print("Shutting down...")
    db_init_task.cancel()
    await close_database()
    print("Shutdown complete")


app = FastAPI(
    title="Gym Management System",
    description="A comprehensive gym management backend with FastAPI and MongoDB",
    version="2.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list(),
    # Credentials are only needed for cookie-based auth; JWT in Authorization header doesn't require it.
    allow_credentials="*" not in settings.cors_origins_list(),
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(attendance.router)
app.include_router(workout_library.router)
app.include_router(member_workout.router)
app.include_router(progress_new.router)
app.include_router(membership.router)
app.include_router(dashboard.router)
app.include_router(qr_code.router)
app.include_router(reports.router)
app.include_router(classes.router)
app.include_router(bookings.router)
app.include_router(availability.router)
app.include_router(payments.router)
app.include_router(messages.router)
app.include_router(notifications.router)
app.include_router(challenges.router)
app.include_router(weight_log.router)



@app.get("/")
async def root():
    return {
        "message": "Welcome to Gym Management System API",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc"
    }


@app.get("/health")
async def health_check():
    """Enhanced health check endpoint"""
    return {
        "status": "healthy",
        "version": "2.0.0",
        "features": {
            "workout_library": "enabled",
            "member_workout_assignments": "enabled",
            "advanced_routines": "enabled",
            "progress_tracking": "enabled",
            "token_expiry": "365 days"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
