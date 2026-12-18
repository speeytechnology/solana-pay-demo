from __future__ import annotations

import os

import httpx
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

app = FastAPI(title="Speey Solana Pay Demo", version="0.1.0")

GATEWAY_URL = os.environ.get("GATEWAY_URL", "http://127.0.0.1:8090")
MERCHANT_ID = os.environ.get("MERCHANT_ID", "speey-demo")
DEFAULT_LAMPORTS = int(os.environ.get("DEMO_LAMPORTS", "1000000"))
RECIPIENT = os.environ.get("DEMO_RECIPIENT", "")


class CheckoutRequest(BaseModel):
    lamports: int | None = Field(None, gt=0)
    recipient: str | None = None


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "gateway": GATEWAY_URL}


@app.get("/", response_class=HTMLResponse)
def index() -> str:
    return """<!DOCTYPE html>
<html lang="en">
<head><meta charset="utf-8"><title>Speey Solana Pay Demo</title></head>
<body>
  <h1>Speey Solana Pay Demo</h1>
  <p>Use the API or curl against <code>/checkout</code> to create a gateway intent, then pay with Phantom on devnet.</p>
  <ol>
    <li>POST <code>/checkout</code> with optional <code>recipient</code> and <code>lamports</code></li>
    <li>Send SOL to <code>recipient</code> for <code>lamports</code></li>
    <li>POST <code>/confirm/{intent_id}</code> with <code>signature</code></li>
  </ol>
  <p><a href="/docs">OpenAPI docs</a></p>
</body>
</html>"""


@app.post("/checkout")
def checkout(body: CheckoutRequest | None = None) -> dict:
    recipient = (body.recipient if body and body.recipient else None) or RECIPIENT
    lamports = (body.lamports if body and body.lamports else None) or DEFAULT_LAMPORTS
    if not recipient:
        raise HTTPException(
            status_code=400,
            detail="set DEMO_RECIPIENT env or pass recipient in body",
        )
    payload = {
        "merchant_id": MERCHANT_ID,
        "recipient": recipient,
        "lamports": lamports,
        "label": "Speey demo checkout",
    }
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(f"{GATEWAY_URL.rstrip('/')}/v1/intents", json=payload)
    if resp.status_code >= 400:
        raise HTTPException(status_code=resp.status_code, detail=resp.text)
    data = resp.json()
    return {
        **data,
        "pay_instructions": {
            "network": "solana-devnet (use same RPC as gateway)",
            "send_lamports": lamports,
            "to": recipient,
            "then_confirm": f"/confirm/{data['intent_id']}",
        },
    }


class ConfirmBody(BaseModel):
    signature: str


@app.post("/confirm/{intent_id}")
def confirm(intent_id: str, body: ConfirmBody) -> dict:
    with httpx.Client(timeout=30.0) as client:
        resp = client.post(
            f"{GATEWAY_URL.rstrip('/')}/v1/intents/{intent_id}/confirm",
            json={"signature": body.signature},
        )
    if resp.status_code >= 400:
        raise HTTPException(status_code=resp.status_code, detail=resp.text)
    return resp.json()