"""API HTTP : uv run uvicorn anonymiseur_fr.api:app

Sans état : la table de correspondance est rendue au client, le serveur ne garde aucune donnée personnelle.
"""

from functools import lru_cache
from importlib.metadata import version

from fastapi import FastAPI
from pydantic import BaseModel, Field

from anonymiseur_fr.core import Anonymiseur

app = FastAPI(title="anonymiseur-fr", version=version("anonymiseur-fr"))

MAX = 100_000  # caractères : borne l'entrée pour éviter de bloquer spaCy sur un texte énorme


class Texte(BaseModel):
    texte: str = Field(max_length=MAX)


class Masque(BaseModel):
    texte: str
    table: dict[str, str]


class ARetablir(BaseModel):
    texte: str = Field(max_length=MAX)
    table: dict[str, str]


@lru_cache
def _anonymiseur() -> Anonymiseur:
    return Anonymiseur()  # chargé une fois, au premier appel


@app.post("/masquer", response_model=Masque)
def masquer(req: Texte) -> Masque:
    texte, table = _anonymiseur().masquer(req.texte)
    return Masque(texte=texte, table=table)


@app.post("/retablir", response_model=Texte)
def retablir(req: ARetablir) -> Texte:
    return Texte(texte=Anonymiseur.retablir(req.texte, req.table))


@app.get("/sante")
def sante() -> dict[str, str]:
    return {"statut": "ok"}
