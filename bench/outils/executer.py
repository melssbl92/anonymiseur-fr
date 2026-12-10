"""Lance un adaptateur sur le corpus : python executer.py adaptateur.py corpus.jsonl sortie.json

Bibliothèque standard seulement : ce script tourne dans l'environnement isolé de chaque outil.
Un adaptateur définit NOM, PAQUET et charger(), qui rend une fonction texte -> [(début, fin, type)] ;
sa docstring décrit sa configuration et part dans les résultats.
"""

import importlib.util
import json
import platform
import sys
import time
from importlib.metadata import version


def main(chemin_adaptateur: str, chemin_corpus: str, chemin_sortie: str) -> None:
    spec = importlib.util.spec_from_file_location("adaptateur", chemin_adaptateur)
    assert spec and spec.loader
    adaptateur = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adaptateur)
    with open(chemin_corpus, encoding="utf-8") as f:
        documents = [json.loads(ligne) for ligne in f]

    debut = time.perf_counter()
    detecter = adaptateur.charger()
    detecter(documents[0]["texte"])  # échauffement : caches et compilation hors du temps mesuré
    chargement = time.perf_counter() - debut

    debut = time.perf_counter()
    predictions = {d["id"]: [list(p) for p in detecter(d["texte"])] for d in documents}
    duree = time.perf_counter() - debut
    mots = sum(len(d["texte"].split()) for d in documents)

    resultat = {
        "outil": adaptateur.NOM,
        "version": version(adaptateur.PAQUET),
        "configuration": " ".join(adaptateur.__doc__.split()),
        "python": platform.python_version(),
        "chargement_s": round(chargement, 2),
        "secondes_par_1000_mots": round(duree / mots * 1000, 4),
        "predictions": predictions,
    }
    with open(chemin_sortie, "w", encoding="utf-8") as f:
        json.dump(resultat, f, ensure_ascii=False)


if __name__ == "__main__":
    main(*sys.argv[1:])
