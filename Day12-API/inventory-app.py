"""Read-only stock snapshots for the order service."""
from time import sleep

from flask import Flask, request

app = Flask(__name__)
STOCK = {1: 5, 2: 0}


@app.get("/inventory/<int:product_id>")
def inventory(product_id):
    if request.args.get("demo") == "slow":
        sleep(1.5)  # Deliberately exceed the default read timeout.
    if product_id not in STOCK:
        return {"error": "No stock record"}, 404
    return {"product_id": product_id, "available": STOCK[product_id]}


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5102)

