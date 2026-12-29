from pathlib import Path

from fastapi import FastAPI
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from . import agent

app = FastAPI(title="Agen Analisis Kerentanan Pangan")
STATIC = Path(__file__).parent / "static"


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.post("/api/analyze")
def analyze():
    return agent.analyze()


app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.get("/")
def index():
    return FileResponse(STATIC / "index.html")
