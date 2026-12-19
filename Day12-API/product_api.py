"""Compare sequential and concurrent lookups using local simulated I/O."""
import asyncio
from time import perf_counter

from fastapi import FastAPI

app = FastAPI(title="Product lookup")


async def lookup(field: str, value: int) -> tuple[str, int]:
    # Stand in for a nonblocking network call.
    await asyncio.sleep(0.2)
    return field, value


@app.get("/products/{product_id}")
async def product(product_id: int, concurrent: bool = True):
    start = perf_counter()
    if concurrent:
        results = await asyncio.gather(lookup("price", 30), lookup("stock", 7))
    else:
        results = [await lookup("price", 30), await lookup("stock", 7)]
    return {
        "id": product_id,
        **dict(results),
        "concurrent": concurrent,
        "elapsed_ms": round((perf_counter() - start) * 1000),
    }
