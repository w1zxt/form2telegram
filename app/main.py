"""Website form endpoint that forwards validated leads to Telegram."""
import os
import time
from collections import defaultdict

import httpx
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel, Field

app = FastAPI(title="Form2Telegram", version="0.1.0")
_recent_requests: dict[str, list[float]] = defaultdict(list)


class Lead(BaseModel):
    name: str = Field(min_length=1, max_length=80)
    email: str = Field(min_length=3, max_length=254)
    message: str = Field(min_length=3, max_length=2000)


def allow_request(client_key: str, now: float | None = None, limit: int = 5) -> bool:
    """Allow up to limit requests per client in a rolling 60-second window."""
    current = time.monotonic() if now is None else now
    recent = [stamp for stamp in _recent_requests[client_key] if current - stamp < 60]
    if len(recent) >= limit:
        _recent_requests[client_key] = recent
        return False
    recent.append(current)
    _recent_requests[client_key] = recent
    return True


def format_message(lead: Lead) -> str:
    return (
        "New website request\n"
        f"Name: {lead.name}\n"
        f"Email: {lead.email}\n"
        f"Message: {lead.message}"
    )


@app.get("/health")
async def health():
    return {"ok": True}


@app.post("/submit")
async def submit(lead: Lead, request: Request):
    client_key = request.client.host if request.client else "unknown"
    if not allow_request(client_key):
        raise HTTPException(status_code=429, detail="Too many requests")

    token = os.getenv("BOT_TOKEN")
    chat_id = os.getenv("CHAT_ID")
    if not token or not chat_id:
        raise HTTPException(status_code=503, detail="Notification service is not configured")

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    try:
        async with httpx.AsyncClient(timeout=10) as client:
            response = await client.post(
                url,
                json={"chat_id": chat_id, "text": format_message(lead)},
            )
        if response.status_code != 200:
            raise HTTPException(status_code=502, detail="Notification provider rejected the request")
    except httpx.HTTPError:
        raise HTTPException(status_code=502, detail="Notification provider is unavailable") from None

    return {"ok": True}
