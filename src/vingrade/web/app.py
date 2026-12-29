"""The FastAPI application."""

from fastapi import FastAPI

app = FastAPI(title="VinGrade")


@app.get("/health")
def health() -> dict[str, str]:
    """Report that the app is running."""
    return {"status": "ok"}
