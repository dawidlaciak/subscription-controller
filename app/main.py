from fastapi import FastAPI

from .routers import subscriptions, users

app = FastAPI()


@app.get("/health")
def get_app_status():
    return {"status": "healthy"}


app.include_router(subscriptions.router)
app.include_router(users.router)
