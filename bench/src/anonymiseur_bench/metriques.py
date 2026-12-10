"""Scores d'un outil sur le corpus, avec intervalles de confiance à 95 % par bootstrap sur les documents.

Une prédiction est (début, fin, type) ; un type hors de la taxonomie du corpus s'écrit AUTRE : il compte pour
la protection (le texte est masqué) mais jamais comme bonne réponse typée.
"""

from collections import defaultdict
from collections.abc import Callable
from typing import Any

import numpy as np

# Barème de gravité : justification de chaque niveau dans docs/benchmark.md.
POIDS = {
    "NIR": 5,
    "NUMERO_FISCAL": 5,
    "CARTE_IDENTITE": 5,
    "PASSEPORT": 5,
    "PERSONNE": 4,
    "IBAN": 4,
    "RIB": 4,
    "CARTE_BANCAIRE": 4,
    "ADRESSE": 3,
    "EMAIL": 3,
    "TELEPHONE": 3,
    "DATE_NAISSANCE": 2,
    "SIREN": 1,
    "SIRET": 1,
    "BIC": 1,
}
TIRAGES = 1000

Prediction = tuple[int, int, str]
Intervalle = tuple[float, float, float]


def _significatifs(texte: str, debut: int, fin: int) -> set[int]:
    """Positions des lettres et chiffres : un espace ou une virgule laissés visibles ne révèlent rien."""
    return {i for i in range(debut, fin) if texte[i].isalnum()}


def compter(document: dict[str, Any], predictions: list[Prediction]) -> dict[str, float]:
    """Compteurs d'un document : ils s'additionnent d'un document à l'autre, d'où le bootstrap par simple somme."""
    c: dict[str, float] = defaultdict(float)
    texte = document["texte"]
    masque = set().union(*(_significatifs(texte, d, f) for d, f, _ in predictions))

    for e in document["entites"]:
        t, poids = e["type"], POIDS[e["type"]]
        protegee = _significatifs(texte, e["debut"], e["fin"]) <= masque
        c[f"entites|{t}"] += 1
        c[f"protegees|{t}"] += protegee
        c["entites"] += 1
        c["protegees"] += protegee
        c["poids"] += poids
        c["poids_proteges"] += poids * protegee
        c[f"strict_ok|{t}"] += any((d, f, pt) == (e["debut"], e["fin"], t) for d, f, pt in predictions)
        c[f"trouvees|{t}"] += any(pt == t and d < e["fin"] and f > e["debut"] for d, f, pt in predictions)

    for d, f, pt in predictions:
        c[f"predictions|{pt}"] += 1
        c[f"predictions_justes|{pt}"] += any(
            e["type"] == pt and d < e["fin"] and f > e["debut"] for e in document["entites"]
        )

    for leurre in document["leurres"]:
        c[f"leurres|{leurre['type']}"] += 1
        c[f"leurres_masques|{leurre['type']}"] += bool(_significatifs(texte, leurre["debut"], leurre["fin"]) & masque)
        c["leurres"] += 1
        c["leurres_masques"] += bool(_significatifs(texte, leurre["debut"], leurre["fin"]) & masque)

    personnels = set().union(*(_significatifs(texte, e["debut"], e["fin"]) for e in document["entites"]))
    c["caracteres_masques"] += len(masque)
    c["caracteres_masques_personnels"] += len(masque & personnels)
    return c


def _ratio(n: str, d: str) -> Callable[[dict[str, np.ndarray]], np.ndarray]:
    return lambda s: s[n] / np.maximum(s[d], 1)


def _f1(t: str, strict: bool) -> Callable[[dict[str, np.ndarray]], np.ndarray]:
    def f1(s: dict[str, np.ndarray]) -> np.ndarray:
        justes = s[f"strict_ok|{t}"] if strict else s[f"predictions_justes|{t}"]
        precision = justes / np.maximum(s[f"predictions|{t}"], 1)
        rappel = (s[f"strict_ok|{t}"] if strict else s[f"trouvees|{t}"]) / np.maximum(s[f"entites|{t}"], 1)
        return 2 * precision * rappel / np.maximum(precision + rappel, 1e-12)

    return f1


def scorer(corpus: list[dict[str, Any]], predictions: dict[str, list[Prediction]]) -> dict[str, Any]:
    comptes = [compter(d, predictions.get(d["id"], [])) for d in corpus]
    cles = sorted({k for c in comptes for k in c})
    matrice = np.array([[c.get(k, 0.0) for k in cles] for c in comptes])
    # Chaque tirage pondère les documents par leur nombre d'apparitions dans un rééchantillon avec remise.
    tirages = np.random.default_rng(0).multinomial(len(corpus), [1 / len(corpus)] * len(corpus), size=TIRAGES)

    def mesurer(lignes: np.ndarray, metrique: Callable[[dict[str, np.ndarray]], np.ndarray]) -> Intervalle:
        def sommes(poids: np.ndarray) -> dict[str, np.ndarray]:
            return defaultdict(lambda: np.zeros(len(poids)), zip(cles, (poids @ matrice[lignes]).T, strict=True))

        valeur = float(metrique(sommes(np.ones((1, len(lignes)))))[0])
        bas, haut = np.percentile(metrique(sommes(tirages[:, lignes])), [2.5, 97.5])
        return round(valeur, 4), round(float(bas), 4), round(float(haut), 4)

    tous = np.arange(len(corpus))
    resultats: dict[str, Any] = {
        "protection": mesurer(tous, _ratio("protegees", "entites")),
        "protection_ponderee": mesurer(tous, _ratio("poids_proteges", "poids")),
        "leurres_masques": mesurer(tous, _ratio("leurres_masques", "leurres")),
        "precision_caracteres": mesurer(tous, _ratio("caracteres_masques_personnels", "caracteres_masques")),
        "par_type": {},
        "par_document": {},
        "par_bruit": {},
        "leurres_par_type": {},
    }
    for t in POIDS:
        resultats["par_type"][t] = {
            "entites": int(sum(c.get(f"entites|{t}", 0) for c in comptes)),
            "protection": mesurer(tous, _ratio(f"protegees|{t}", f"entites|{t}")),
            "precision": mesurer(tous, _ratio(f"predictions_justes|{t}", f"predictions|{t}")),
            "rappel": mesurer(tous, _ratio(f"trouvees|{t}", f"entites|{t}")),
            "f1": mesurer(tous, _f1(t, strict=False)),
            "f1_strict": mesurer(tous, _f1(t, strict=True)),
        }
    for t in sorted({leurre["type"] for d in corpus for leurre in d["leurres"]}):
        resultats["leurres_par_type"][t] = mesurer(tous, _ratio(f"leurres_masques|{t}", f"leurres|{t}"))
    for type_document in sorted({d["type_document"] for d in corpus}):
        lignes = np.array([i for i, d in enumerate(corpus) if d["type_document"] == type_document], dtype=int)
        resultats["par_document"][type_document] = mesurer(lignes, _ratio("protegees", "entites"))
    for nom, garder in {"propre": lambda d: not d["bruits"], "bruite": lambda d: bool(d["bruits"])}.items():
        lignes = np.array([i for i, d in enumerate(corpus) if garder(d)], dtype=int)
        if len(lignes):
            resultats["par_bruit"][nom] = mesurer(lignes, _ratio("protegees", "entites"))
    return resultats
