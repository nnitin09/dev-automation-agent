import os
from typing import Any, Dict, List

import httpx
from dotenv import load_dotenv

load_dotenv()

GITHUB_API_BASE = "https://api.github.com"


def _get_headers() -> Dict[str, str]:
    headers = {"Accept": "application/vnd.github+json"}
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    return headers


async def fetch_open_issues(owner: str, repo: str, limit: int = 10) -> List[Dict[str, Any]]:
    url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/issues"
    params = {"state": "open", "per_page": limit}
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(url, headers=_get_headers(), params=params)
        resp.raise_for_status()
        items = resp.json()
    return [
        {
            "number": item["number"],
            "title": item["title"],
            "url": item["html_url"],
            "created_at": item["created_at"],
            "labels": [lbl["name"] for lbl in item.get("labels", [])],
        }
        for item in items
        if "pull_request" not in item
    ]


async def fetch_failed_ci_runs(owner: str, repo: str, limit: int = 10) -> List[Dict[str, Any]]:
    url = f"{GITHUB_API_BASE}/repos/{owner}/{repo}/actions/runs"
    params = {"status": "failure", "per_page": limit}
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(url, headers=_get_headers(), params=params)
        resp.raise_for_status()
        runs = resp.json().get("workflow_runs", [])
    return [
        {
            "id": run["id"],
            "name": run["name"],
            "branch": run["head_branch"],
            "conclusion": run["conclusion"],
            "url": run["html_url"],
            "created_at": run["created_at"],
        }
        for run in runs
    ]


async def monitor_repository(owner: str, repo: str) -> Dict[str, Any]:
    issues = await fetch_open_issues(owner, repo)
    failed_runs = await fetch_failed_ci_runs(owner, repo)
    return {
        "repository": f"{owner}/{repo}",
        "open_issues_count": len(issues),
        "open_issues": issues,
        "failed_ci_runs_count": len(failed_runs),
        "failed_ci_runs": failed_runs,
    }
