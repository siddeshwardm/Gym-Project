from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
import logging

from app.core.config import settings
from app.core.database import close_database, get_database
from app.core.database_indexes import create_indexes
from app.core.logging_setup import setup_logging, get_recent_logs


# ---------- LIFESPAN FUNCTION (must be above app) ----------
@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_logging(log_level="INFO")
    logger = logging.getLogger("gym-app")
    logger.info("Starting Gym Management System...")

    async def init_db_background():
        try:
            db = await get_database()
            await create_indexes(db)
            logger.info("Database initialized")
        except Exception as e:
            logger.warning(f"Database init skipped: {e}")

    db_init_task = asyncio.create_task(init_db_background())

    yield

    logger.info("Shutting down...")
    db_init_task.cancel()
    await close_database()
    logger.info("Shutdown complete")


# ---------- CREATE FASTAPI APP ----------
app = FastAPI(
    title="Gym Management System",
    description="A comprehensive gym management backend with FastAPI and MongoDB",
    version="2.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list(),
    allow_credentials="*" not in settings.cors_origins_list(),
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list(),
    allow_credentials="*" not in settings.cors_origins_list(),
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/logs")
async def logs_page():
    # Simple HTML page that shows the recent logs from /logs/data
    return """
    <!doctype html>
    <html>
      <head>
        <meta charset='utf-8' />
        <meta name='viewport' content='width=device-width, initial-scale=1' />
        <title>Gym Logs</title>
        <style>
          body { font-family: monospace; background: #0b1020; color: #e6e6e6; margin: 0; }
          header { padding: 12px 16px; background: #111a33; position: sticky; top: 0; }
          pre { white-space: pre-wrap; word-break: break-word; padding: 16px; }
          .meta { color: #9fb3ff; font-size: 12px; }
        </style>
      </head>
      <body>
        <header>
          <div style='font-weight:700'>Gym Management System - Logs</div>
          <div class='meta'>Refreshes automatically every 1s</div>
        </header>
        <pre id='out'>Loading logs...</pre>
        <script>
          async function load(){
            const res = await fetch('/logs/data');
            const data = await res.json();
            document.getElementById('out').textContent = data.lines.join('\n');
          }
          load();
          setInterval(load, 1000);
        </script>
      </body>
    </html>
    """


@app.get("/logs/data")
async def logs_data(limit: int = 200):
    # Return JSON so the HTML can poll
    return {"lines": get_recent_logs(limit=limit)}


from app.routers import (
    auth,
    admin,
    attendance,
    membership,
    dashboard,
    qr_code,
    workout_library,
    progress_new,
    member_workout,
    reports,
    classes,
    bookings,
    availability,
    payments,
    messages,
    notifications,
    challenges,
    weight_log,
)







app.include_router(auth.router)
app.include_router(admin.router)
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
