import os

from fastapi import FastAPI

app = FastAPI(title="Azure doc assistant")


@app.get("/health")
def health():
    status = "broken" if os.getenv("CONTAINER_APP_NAME") else "ok"
    return {"status": status, "commit": os.getenv("GIT_SHA", "local")}