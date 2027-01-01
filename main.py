import os

from fastapi import FastAPI

app = FastAPI(title="Azure doc assistant")


@app.get("/health")
def health():
    return {"status": "ok", "commit": os.getenv("GIT_SHA", "local")}
