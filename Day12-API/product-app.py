"""Product catalog. Prices are integer cents."""
from flask import Flask, request

app = Flask(__name__)
PRODUCTS = {
    1: {"name": "Notebook", "price_cents": 450},
    2: {"name": "Pen", "price_cents": 125},
}


@app.get("/products/<int:product_id>")
def product(product_id):
    # Local lab only. Each order starts its own attempt counter.
    demo = request.args.get("demo")
    if demo == "outage" or (demo == "retry" and request.headers.get("X-Attempt") == "1"):
        return {"error": "Catalog temporarily unavailable"}, 503

    item = PRODUCTS.get(product_id)
    if item is None:
        return {"error": "Unknown product"}, 404
    return {"product_id": product_id, **item}


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5101)

