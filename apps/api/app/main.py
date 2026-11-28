from fastapi import FastAPI

app = FastAPI(title="NIRMAAN 2.0 API", version="0.1.0", openapi_url="/openapi.json")


@app.get("/health", tags=["infrastructure"])
def health() -> dict[str, str]:
    """Infrastructure liveness check; not a product endpoint."""
    return {"status": "ok"}
