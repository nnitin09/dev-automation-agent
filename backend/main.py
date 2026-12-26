from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl

from agents.form_filler import fill_form
from agents.repo_monitor import monitor_repository

app = FastAPI(title="Dev Automation Agent", version="1.0.0")


class FillFormRequest(BaseModel):
    url: HttpUrl
    submit: bool = False


class MonitorRequest(BaseModel):
    owner: str
    repo: str


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.post("/api/fill-form")
async def api_fill_form(payload: FillFormRequest):
    try:
        result = await fill_form(str(payload.url), submit=payload.submit)
        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.post("/api/monitor")
async def api_monitor(payload: MonitorRequest):
    try:
        result = await monitor_repository(payload.owner, payload.repo)
        return result
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))
