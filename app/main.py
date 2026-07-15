"""Specificatiesysteem Ingangscontrole — Dutch Grill Specialties.

Start met:  uvicorn app.main:app --port 8000
Controleur: http://localhost:8000/
Beheer:     http://localhost:8000/beheer
"""

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pathlib import Path

from . import db
from .routes_controle import router as controle_router
from .routes_beheer import router as beheer_router

db.init()

app = FastAPI(title="Specificatiesysteem Ingangscontrole")

app.mount("/static", StaticFiles(directory=Path(__file__).parent / "static"), name="static")
app.mount("/media", StaticFiles(directory=db.DATA_DIR), name="media")

app.include_router(controle_router)
app.include_router(beheer_router)
