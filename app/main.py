from fastapi import FastAPI

from .routers import subscriptions

app = FastAPI()


@app.get("/health")
def get_app_status():
    return {"status": "healthy"}


app.include_router(subscriptions.router)
