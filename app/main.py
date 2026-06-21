from fastapi import FastAPI

from app.routers import clients, orders, products

app = FastAPI(
    title="Order Service API",
    version="0.1.0",
    description="A small order accounting service for business systems.",
)

app.include_router(clients.router)
app.include_router(products.router)
app.include_router(orders.router)


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    """Return service availability status."""
    return {"status": "ok"}
