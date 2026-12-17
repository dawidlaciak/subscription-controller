from fastapi import FastAPI

app = FastAPI()

@app.get("/health")
def get_app_status():
    return {"status": "healthy"}