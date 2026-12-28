from fastapi import FastAPI

from config import settings

app = FastAPI(title=settings.APP_NAME)


@app.get("/health")
def health():
    # K8s readiness/liveness probe เรียก endpoint นี้
    return {"status": "ok"}


@app.get("/hello/{name}")
def hello(name: str):
    return {"message": f"{settings.GREETING} {name}"}
