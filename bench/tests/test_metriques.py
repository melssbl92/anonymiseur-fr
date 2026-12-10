import pytest

from anonymiseur_bench.metriques import compter, scorer

TEXTE = "Jean Dupont NIR 1 85 05 78 006 084 91 dossier 123"
DOCUMENT = {
    "id": "d1",
    "type_document": "email_client",
    "bruits": [],
    "texte": TEXTE,
    "entites": [{"debut": 0, "fin": 11, "type": "PERSONNE"}, {"debut": 16, "fin": 37, "type": "NIR"}],
    "leurres": [{"debut": 46, "fin": 49, "type": "NIR"}],
}
PREDICTIONS = [(0, 4, "PERSONNE"), (16, 37, "NIR"), (46, 49, "AUTRE")]


def test_compteurs_calcules_a_la_main():
    c = compter(DOCUMENT, PREDICTIONS)
    assert (c["protegees"], c["entites"]) == (1, 2)  # « Dupont » reste visible : le nom n'est pas protégé
    assert (c["poids_proteges"], c["poids"]) == (5, 9)
    assert (c["strict_ok|NIR"], c["strict_ok|PERSONNE"], c["trouvees|PERSONNE"]) == (1, 0, 1)
    assert (c["leurres_masques"], c["leurres"]) == (1, 1)
    assert (c["caracteres_masques_personnels"], c["caracteres_masques"]) == (4 + 15, 4 + 15 + 3)


def test_espaces_non_masques_sans_effet():
    nir_par_morceaux = [(16, 17, "NIR"), (18, 37, "NIR"), (0, 11, "PERSONNE")]
    assert compter(DOCUMENT, nir_par_morceaux)["protegees"] == 2


def test_scores_et_intervalles():
    r = scorer([DOCUMENT], {"d1": PREDICTIONS})
    assert r["protection"] == (0.5, 0.5, 0.5)  # un seul document : tous les tirages sont identiques
    assert r["protection_ponderee"][0] == pytest.approx(5 / 9, abs=1e-4)
    assert r["par_type"]["PERSONNE"]["f1"][0] == 1.0
    assert r["par_type"]["PERSONNE"]["f1_strict"][0] == 0.0
    assert r["precision_caracteres"][0] == pytest.approx(19 / 22, abs=1e-4)


def test_intervalle_encadre_la_valeur():
    documents = [dict(DOCUMENT, id=f"d{i}") for i in range(40)]
    predictions = {f"d{i}": PREDICTIONS if i % 2 else [] for i in range(40)}
    valeur, bas, haut = scorer(documents, predictions)["protection"]
    assert valeur == 0.25 and bas < valeur < haut
