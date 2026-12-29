import logging
from contextlib import asynccontextmanager
from datetime import UTC

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from fastapi import FastAPI

from .maintenance import run_refresh_job
from .routers import auth, subscriptions, users

logging.basicConfig(level=logging.INFO)

scheduler = AsyncIOScheduler()

@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.add_job(run_refresh_job)
    scheduler.add_job(run_refresh_job, id="refresh-next-payment-date", trigger=CronTrigger(hour=0, minute=5, timezone=UTC))
    scheduler.start()
    print(scheduler.get_job("refresh-next-payment-date").next_run_time)
    try:
        yield
    finally:
        scheduler.shutdown()

app = FastAPI(lifespan=lifespan)

@app.get("/health")
def get_app_status():
    return {"status": "healthy"}


app.include_router(auth.router)
app.include_router(subscriptions.router)
app.include_router(users.router)
