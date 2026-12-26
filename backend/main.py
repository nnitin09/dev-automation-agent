import json
from pathlib import Path
from typing import Any

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, HttpUrl

from agents.form_filler import fill_form
from agents.repo_monitor import monitor_repository

app = FastAPI(title="Dev Automation Agent", version="1.0.0")

PROFILE_PATH = Path(__file__).resolve().parent / "config" / "profile.json"


class FillFormRequest(BaseModel):
    url: HttpUrl
    submit: bool = False


class MonitorRequest(BaseModel):
    owner: str
    repo: str


@app.get("/health")
async def health_check():
    return {"status": "ok"}


@app.get("/api/profile")
async def api_get_profile():
    try:
        if not PROFILE_PATH.exists():
            raise HTTPException(status_code=404, detail="Profile file not found")
        with PROFILE_PATH.open("r", encoding="utf-8") as f:
            return json.load(f)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


@app.put("/api/profile")
async def api_update_profile(payload: dict[str, Any]):
    try:
        PROFILE_PATH.parent.mkdir(parents=True, exist_ok=True)
        with PROFILE_PATH.open("w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2)
            f.write("\n")
        return {"status": "updated", "profile": payload}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc))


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
