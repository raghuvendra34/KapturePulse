from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import random

app = FastAPI(title="KapturePulse Enterprise Mock API")

ORDERS = {
    "ORD-901": {"customer": "Aarav Sharma", "domain": "E-Commerce", "amount": 1450, "status": "PAYMENT_STUCK", "sla_mins": 12},
    "ORD-902": {"customer": "Priya Nair", "domain": "BFSI", "amount": 18500, "status": "DISPUTED_TXN", "sla_mins": 4},
}

class RefundReq(BaseModel):
    order_id: str
    reason: str

@app.get("/api/v1/orders/{order_id}")
def get_order(order_id: str):
    if random.random() < 0.2:
        raise HTTPException(status_code=504, detail="Upstream ERP Webhook Timeout")
    return ORDERS.get(order_id) or (_ for _ in ()).throw(HTTPException(404, "Order not found"))

@app.post("/api/v1/refund")
def process_refund(req: RefundReq):
    order = ORDERS.get(req.order_id)
    if not order:
        raise HTTPException(404, "Order not found")
    order["status"] = "REFUND_INITIATED"
    return {"status": "SUCCESS", "order_id": req.order_id, "refunded": order["amount"]}
