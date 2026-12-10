import json
import sys

import pytest

from anonymiseur_bench import generateur, rapport
from anonymiseur_bench.__main__ import ADAPTATEURS, OUTILS, Outil, executer

RESULTAT = {
    "outil": "X",
    "version": "1.0",
    "protection": [0.5, 0.4, 0.6],
    "protection_ponderee": [0.5, 0.4, 0.6],
    "leurres_masques": [0.0, 0.0, 0.0],
    "precision_caracteres": [1.0, 1.0, 1.0],
    "secondes_par_1000_mots": 0.0123,
}


def test_adaptateurs_presents():
    for outil in OUTILS.values():
        assert (ADAPTATEURS / outil.adaptateur).exists()


def test_executer_motifs(tmp_path, monkeypatch):
    corpus = tmp_path / "corpus.jsonl"
    generateur.ecrire(generateur.generer(documents_par_type=1), corpus)
    monkeypatch.setattr(generateur, "CORPUS", corpus)
    sortie = tmp_path / "motifs.json"

    executer("motifs", Outil("outil_motifs.py"), sortie)

    resultat = json.loads(sortie.read_text())
    assert resultat["outil"] == "Motifs seuls" and len(resultat["predictions"]) == 7
    assert "sans clé de contrôle" in resultat["configuration"]
    assert sys.version.startswith(resultat["python"])


def test_pourcentages():
    assert rapport.pourcentage([0.5234, 0.51, 0.536]) == "52.3% [51.0–53.6]"
    assert rapport.pourcentage([0.5234, 0.51, 0.536], "fr") == "52,3 % [51,0–53,6]"


def test_insertion_entre_balises(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text(f"avant\n{rapport.DEBUT}\nancien\n{rapport.FIN}\naprès\n")
    rapport.inserer(readme, rapport.tableau_principal([RESULTAT], "en"))
    texte = readme.read_text()
    assert "ancien" not in texte and "| X | 1.0 | **50.0% [40.0–60.0]** |" in texte
    assert texte.startswith("avant\n") and texte.endswith("après\n")


def test_balises_absentes(tmp_path):
    readme = tmp_path / "README.md"
    readme.write_text("rien")
    with pytest.raises(AssertionError):
        rapport.inserer(readme, "")


def test_bench_de_bout_en_bout(tmp_path, monkeypatch):
    from anonymiseur_bench import __main__ as bench

    for readme in ("README.md", "README.fr.md"):
        (tmp_path / readme).write_text(f"{rapport.DEBUT}\n{rapport.FIN}\n")
    monkeypatch.setattr(bench, "RACINE", tmp_path)
    monkeypatch.setattr(bench, "RESULTATS", tmp_path / "bench" / "resultats")
    monkeypatch.setattr(generateur, "CORPUS", tmp_path / "corpus.jsonl")

    bench.main(["--outils", "motifs"])

    scores = json.loads((tmp_path / "bench" / "resultats" / "motifs.json").read_text())
    assert scores["protection"][1] <= scores["protection"][0] <= scores["protection"][2]
    assert "| Motifs seuls |" in (tmp_path / "README.md").read_text()
    assert "Entités entièrement masquées" in (tmp_path / "README.fr.md").read_text()
    assert "## Decoys masked" in (tmp_path / "bench" / "resultats" / "RESULTATS.md").read_text()


def test_outil_inconnu():
    from anonymiseur_bench import __main__ as bench

    with pytest.raises(SystemExit):
        bench.main(["--outils", "inexistant"])
