from fastapi.testclient import TestClient

from anonymiseur_fr.api import MAX, app

client = TestClient(app)
TEXTE = "Jean Dupont, IBAN FR76 3000 6000 0112 3456 7890 189."


def test_aller_retour_http():
    r = client.post("/masquer", json={"texte": TEXTE})
    assert r.status_code == 200
    masque = r.json()
    assert "Jean Dupont" not in masque["texte"] and "FR76" not in masque["texte"]

    r = client.post("/retablir", json=masque)
    assert r.json()["texte"] == TEXTE


def test_texte_trop_long_refuse():
    assert client.post("/masquer", json={"texte": "a" * (MAX + 1)}).status_code == 422


def test_sante():
    assert client.get("/sante").json() == {"statut": "ok"}
