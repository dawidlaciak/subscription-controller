import logging

from fastapi import FastAPI

from .routers import auth, subscriptions, users

logging.basicConfig(level=logging.INFO)

app = FastAPI()


@app.get("/health")
def get_app_status():
    return {"status": "healthy"}


app.include_router(auth.router)
app.include_router(subscriptions.router)
app.include_router(users.router)
