"""Create pending orders after two read-only HTTP checks."""
import os
from time import sleep
from uuid import uuid4

import httpx
from flask import Flask, request

app = Flask(__name__)
ORDERS = {}
PRODUCT = "http://127.0.0.1:5101/products"
INVENTORY = "http://127.0.0.1:5102/inventory"

# Change these environment variables before starting this process.
RETRIES = int(os.getenv("ORDER_RETRIES", "2"))
TIMEOUT = float(os.getenv("ORDER_TIMEOUT", "0.5"))
BACKOFF = float(os.getenv("ORDER_BACKOFF", "0.1"))
if not (0 <= RETRIES <= 5 and 0 < TIMEOUT <= 10 and 0 <= BACKOFF <= 2):
    raise ValueError("Use 0-5 retries, timeout in (0, 10] and backoff in [0, 2] seconds")

client = httpx.Client(timeout=httpx.Timeout(TIMEOUT), trust_env=False)
TRANSIENT = {502, 503, 504}


class LookupFailed(Exception):
    def __init__(self, message, status):
        super().__init__(message)
        self.status = status


def lookup(service, url, demo, attempts):
    """Retry only safe GET requests after temporary failures."""
    for attempt in range(1, RETRIES + 2):
        attempts[service] = attempt
        try:
            response = client.get(url, params={"demo": demo}, headers={"X-Attempt": str(attempt)})
        except httpx.ConnectTimeout:
            failure = LookupFailed(f"{service} connection timed out", 503)
        except httpx.TimeoutException:
            failure = LookupFailed(f"{service} timed out", 504)
        except (httpx.NetworkError, httpx.RemoteProtocolError):
            failure = LookupFailed(f"{service} unreachable", 503)
        except httpx.RequestError as exc:
            raise LookupFailed(f"{service} request failed", 502) from exc
        else:
            if response.status_code == 200:
                try:
                    return response.json()
                except ValueError as exc:
                    raise LookupFailed(f"Invalid JSON from {service}", 502) from exc
            if response.status_code == 404 and service == "product":
                raise LookupFailed("Unknown product", 404)
            if response.status_code not in TRANSIENT:
                raise LookupFailed(f"Unexpected {service} response", 502)
            failure = LookupFailed(f"{service} returned {response.status_code}", 503)

        app.logger.warning("%s on attempt %s", failure, attempt)
        if attempt > RETRIES:
            raise failure
        sleep(BACKOFF * 2 ** (attempt - 1))


@app.post("/orders")
def create_order():
    body = request.get_json(silent=True)
    if not isinstance(body, dict):
        return {"error": "Send a JSON object"}, 400
    pid, qty = body.get("product_id"), body.get("quantity")
    if any(type(value) is not int or value < 1 for value in (pid, qty)):
        return {"error": "product_id and quantity must be positive integers"}, 400

    demo = request.args.get("demo", "")
    if demo not in ("", "retry", "outage", "slow"):
        return {"error": "Use retry, outage or slow"}, 400
    attempts = {}
    try:
        item = lookup("product", f"{PRODUCT}/{pid}", demo, attempts)
        stock = lookup("inventory", f"{INVENTORY}/{pid}", demo, attempts)
    except LookupFailed as exc:
        return {"error": str(exc), "attempts": attempts}, exc.status

    if not (isinstance(item, dict) and isinstance(stock, dict)
            and item.get("product_id") == stock.get("product_id") == pid
            and isinstance(item.get("name"), str)
            and type(item.get("price_cents")) is int and item["price_cents"] >= 0
            and type(stock.get("available")) is int and stock["available"] >= 0):
        return {"error": "Invalid service data", "attempts": attempts}, 502

    if stock["available"] < qty:
        return {"error": "Insufficient stock", "available": stock["available"],
                "attempts": attempts}, 409

    order = {
        "id": uuid4().hex, "status": "pending", "product_id": pid,
        "name": item["name"], "quantity": qty,
        "total_cents": qty * item["price_cents"], "attempts": attempts,
    }
    ORDERS[order["id"]] = order
    return order, 201


@app.get("/orders/<order_id>")
def get_order(order_id):
    if order_id not in ORDERS:
        return {"error": "Unknown order"}, 404
    return ORDERS[order_id]


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5100)

