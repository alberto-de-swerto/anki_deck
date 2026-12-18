"""Application entry point for local development and the single-container build."""
import os
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import Response
from fastapi.staticfiles import StaticFiles

from .cards import Deck, apkg_bytes
from .generation import router

app = FastAPI(title="AnkiGen", version="1.0", description="English–Russian flashcards from reading passages.")
app.include_router(router, prefix="/api")
app.include_router(router, include_in_schema=False)  # Original generator URLs.


@app.get("/api")
def health():
    return {"message": "FastAPI is working!"}


@app.post("/api/export")
@app.post("/generate-cards-apkg/", include_in_schema=False)
def export_deck(deck: Deck):
    try:
        data = apkg_bytes(deck)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return Response(data, media_type="application/octet-stream", headers={
        "Content-Disposition": 'attachment; filename="ankigen.apkg"',
        "Cache-Control": "no-store",
    })


static = Path(os.getenv("ANKIGEN_DIST", Path(__file__).resolve().parents[1] / "frontend/dist"))
if static.is_dir():
    app.mount("/", StaticFiles(directory=static, html=True), name="studio")
