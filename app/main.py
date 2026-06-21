from fastapi import FastAPI


app = FastAPI(
    title="Order Service API",
    version="0.1.0",
    description="A small order accounting service for business systems.",
)


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    """Return service availability status."""
    return {"status": "ok"}

