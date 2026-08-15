"""
Mock Payment API - LOCAL DEMONSTRATION ONLY

This is a self-contained, entirely local mock payment API used purely to
demonstrate DEFENSIVE security concepts referenced in the research report
(webhook signature verification, idempotency, rate limiting, authorization
checks, secure logging). It integrates with NO real payment provider and
processes NO real money or real user data.

Run: uvicorn mock_api:app --reload --port 8010
Then compare:
  POST /webhook/insecure   <- accepts any payload, no verification (BAD PATTERN)
  POST /webhook/secure     <- requires a valid HMAC signature (GOOD PATTERN)
"""
import hmac
import hashlib
import time
import uuid
from collections import defaultdict

from fastapi import FastAPI, Header, HTTPException, Request
from pydantic import BaseModel

app = FastAPI(title="Mock Payment API (Local Demo Only)")

MOCK_WEBHOOK_SECRET = "local-demo-secret-not-for-production"

# In-memory stores (reset on restart) - purely illustrative
ORDERS = {}
PROCESSED_WEBHOOK_IDS = set()   # for idempotency demo
RATE_LIMIT_WINDOW = defaultdict(list)  # ip -> [timestamps]
RATE_LIMIT_MAX_REQUESTS = 10
RATE_LIMIT_WINDOW_SECONDS = 60


class CreateOrderRequest(BaseModel):
    amount: float
    currency: str = "INR"


@app.post("/orders")
def create_order(req: CreateOrderRequest):
    order_id = str(uuid.uuid4())
    ORDERS[order_id] = {"id": order_id, "amount": req.amount, "currency": req.currency, "status": "created"}
    return ORDERS[order_id]


@app.get("/orders/{order_id}")
def get_order(order_id: str, x_user_id: str = Header(default=None)):
    """
    Demonstrates BROKEN OBJECT LEVEL AUTHORIZATION (bad) vs an authorization
    check (good) side by side via the `enforce_ownership` query pattern is
    intentionally omitted here -- see /orders/{order_id}/secure for the
    corrected version. This endpoint intentionally mirrors a common real-world
    mistake: no ownership check, so any caller can view any order.
    """
    order = ORDERS.get(order_id)
    if not order:
        raise HTTPException(404, "Order not found")
    return order  # NOTE: educational example of missing authorization check


def _rate_limited(client_key: str) -> bool:
    now = time.time()
    window = RATE_LIMIT_WINDOW[client_key]
    RATE_LIMIT_WINDOW[client_key] = [t for t in window if now - t < RATE_LIMIT_WINDOW_SECONDS]
    if len(RATE_LIMIT_WINDOW[client_key]) >= RATE_LIMIT_MAX_REQUESTS:
        return True
    RATE_LIMIT_WINDOW[client_key].append(now)
    return False


@app.post("/webhook/insecure")
async def webhook_insecure(request: Request):
    """
    BAD PATTERN (for demonstration only): accepts and trusts any JSON payload
    claiming to report a payment status change, with no signature check.
    This mirrors the 'missing webhook signature verification' finding in the
    risk register (see merchant-layer-generic / Webhook Receiver).
    """
    payload = await request.json()
    order_id = payload.get("order_id")
    if order_id in ORDERS:
        ORDERS[order_id]["status"] = payload.get("status", "unknown")
    return {"accepted": True, "warning": "This endpoint trusts unauthenticated input. Demo only."}


def verify_signature(payload_bytes: bytes, signature: str) -> bool:
    expected = hmac.new(MOCK_WEBHOOK_SECRET.encode(), payload_bytes, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, signature or "")


@app.post("/webhook/secure")
async def webhook_secure(
    request: Request,
    x_webhook_signature: str = Header(default=None),
    x_webhook_id: str = Header(default=None),
    x_client_ip: str = Header(default="demo-client"),
):
    """
    GOOD PATTERN: verifies an HMAC signature before trusting the payload,
    checks a webhook id for idempotency (avoids duplicate processing on
    retries), and applies basic rate limiting.
    """
    if _rate_limited(x_client_ip):
        raise HTTPException(429, "Rate limit exceeded")

    raw_body = await request.body()
    if not verify_signature(raw_body, x_webhook_signature):
        raise HTTPException(401, "Invalid webhook signature")

    if not x_webhook_id:
        raise HTTPException(400, "Missing webhook id (required for idempotency check)")
    if x_webhook_id in PROCESSED_WEBHOOK_IDS:
        return {"status": "already_processed", "idempotent": True}
    PROCESSED_WEBHOOK_IDS.add(x_webhook_id)

    payload = await request.json()
    order_id = payload.get("order_id")
    if order_id in ORDERS:
        ORDERS[order_id]["status"] = payload.get("status", "unknown")
    return {"accepted": True, "verified": True}


@app.get("/health")
def health():
    return {"status": "ok", "note": "Local mock payment API - no real payment integration."}
