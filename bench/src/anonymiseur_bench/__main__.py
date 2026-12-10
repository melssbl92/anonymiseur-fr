"""uv run bench [--outils a,b] : régénère le corpus, lance chaque outil dans son environnement, écrit les scores
et met à jour les tableaux (README.md, README.fr.md, bench/resultats/RESULTATS.md)."""

import argparse
import json
import os
import platform
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from anonymiseur_bench import generateur, rapport
from anonymiseur_bench.metriques import scorer

RACINE = Path(__file__).parents[3]
ADAPTATEURS = RACINE / "bench" / "outils"
RESULTATS = RACINE / "bench" / "resultats"
SPACY = "https://github.com/explosion/spacy-models/releases/download/{0}-3.8.0/{0}-3.8.0-py3-none-any.whl"


@dataclass(frozen=True)
class Outil:
    adaptateur: str
    python: str | None = None  # None : environnement du projet ; sinon environnement isolé, versions figées
    paquets: tuple[str, ...] = ()


OUTILS = {
    "anonymiseur-fr": Outil("outil_anonymiseur_fr.py"),
    "motifs": Outil("outil_motifs.py"),
    "presidio": Outil("outil_presidio.py", "3.13", ("presidio-analyzer==2.2.366", SPACY.format("fr_core_news_md"))),
    # LLM Guard exige Python < 3.13 et fige sa propre version de Presidio.
    "llm-guard": Outil("outil_llm_guard.py", "3.12", ("llm-guard==0.3.16",)),
    "privaite": Outil(
        "outil_privaite.py",
        "3.13",
        ("privaite==0.8.5", SPACY.format("fr_core_news_md"), SPACY.format("en_core_web_lg")),
    ),
    "gdpr-pseudonymizer": Outil(
        "outil_gdpr_pseudonymizer.py", "3.13", ("gdpr-pseudonymizer==2.3.2", SPACY.format("fr_core_news_lg"))
    ),
    "veil-pii": Outil("outil_veil.py", "3.13", ("veil-pii==0.5.0",)),
    "piimask": Outil("outil_piimask.py", "3.13", ("piimask==0.2.0",)),
}


def executer(nom: str, outil: Outil, sortie: Path) -> None:
    commande = [
        str(ADAPTATEURS / "executer.py"),
        str(ADAPTATEURS / outil.adaptateur),
        str(generateur.CORPUS),
        str(sortie),
    ]
    if outil.python is None:
        subprocess.run([sys.executable, *commande], check=True)
        return
    avec = [arg for paquet in outil.paquets for arg in ("--with", paquet)]
    subprocess.run(
        ["uv", "run", "--isolated", "--no-project", "--python", outil.python, *avec, "python", *commande],
        check=True,
    )


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="bench", description=__doc__)
    parser.add_argument("--outils", default=",".join(OUTILS), help=f"parmi : {', '.join(OUTILS)}")
    args = parser.parse_args(argv)
    noms = args.outils.split(",")
    if inconnus := set(noms) - set(OUTILS):
        parser.error(f"outils inconnus : {', '.join(sorted(inconnus))}")

    corpus = generateur.generer()
    generateur.ecrire(corpus, generateur.CORPUS)
    machine = f"{platform.platform()}, {os.cpu_count()} CPU"
    (RESULTATS / "predictions").mkdir(parents=True, exist_ok=True)
    for nom in noms:
        print(f"[bench] {nom}…", file=sys.stderr)
        sortie = RESULTATS / "predictions" / f"{nom}.json"
        executer(nom, OUTILS[nom], sortie)
        brut = json.loads(sortie.read_text(encoding="utf-8"))
        predictions = {i: [tuple(p) for p in ps] for i, ps in brut.pop("predictions").items()}
        scores = brut | {"machine": machine} | scorer(corpus, predictions)
        (RESULTATS / f"{nom}.json").write_text(
            json.dumps(scores, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
        )

    # Les outils non relancés gardent leurs derniers scores : le tableau couvre tous ceux déjà mesurés.
    fichiers = [RESULTATS / f"{nom}.json" for nom in OUTILS]
    tous = [json.loads(f.read_text(encoding="utf-8")) for f in fichiers if f.exists()]
    rapport.ecrire(tous, corpus, RACINE)


if __name__ == "__main__":
    main()
