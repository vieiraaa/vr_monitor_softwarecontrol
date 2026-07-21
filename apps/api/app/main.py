import logging
from contextlib import asynccontextmanager

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.v1.router import api_router
from app.core.config import settings
from app.db.session import AsyncSessionLocal
from app.services.reports import generate_weekly_report

log = logging.getLogger("scheduler")
scheduler = AsyncIOScheduler()


async def _run_scheduled_weekly_report() -> None:
    async with AsyncSessionLocal() as db:
        try:
            await generate_weekly_report(db)
        except Exception:
            log.exception("Scheduled weekly report generation failed")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Fase 1 requirement: relatório automático toda segunda-feira
    scheduler.add_job(
        _run_scheduled_weekly_report,
        CronTrigger(day_of_week="mon", hour=7, minute=0),
        id="weekly_report",
        replace_existing=True,
    )
    scheduler.start()
    yield
    scheduler.shutdown()


app = FastAPI(title=settings.PROJECT_NAME, lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(api_router, prefix="/api/v1")


@app.get("/health", tags=["health"])
async def health() -> dict[str, str]:
    return {"status": "ok"}
