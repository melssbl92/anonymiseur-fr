"""anonymiseur-fr masquer --table t.json < in.txt > out.txt
anonymiseur-fr retablir --table t.json < reponse.txt
anonymiseur-fr telecharger-modele"""

import argparse
import json
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(
        prog="anonymiseur-fr", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    sub = p.add_subparsers(dest="cmd", required=True)
    for cmd in ("masquer", "retablir"):
        sub.add_parser(cmd).add_argument("--table", type=Path, required=True, help="fichier JSON jeton -> valeur")
    sub.add_parser("telecharger-modele", help="installe le modèle spaCy français (réseau)")
    args = p.parse_args(argv)

    if args.cmd == "telecharger-modele":
        import spacy.cli

        from anonymiseur_fr.core import MODELE_SPACY

        spacy.cli.download(MODELE_SPACY)
        return

    texte = sys.stdin.read()
    if args.cmd == "masquer":
        from anonymiseur_fr.core import Anonymiseur, ModeleAbsentError  # import tardif : charger spaCy coûte ~2 s

        try:
            anonymiseur = Anonymiseur()
        except ModeleAbsentError as e:
            sys.exit(f"anonymiseur-fr : {e}")
        masque, table = anonymiseur.masquer(texte)
        # La table contient les vraies données : on ne la crée lisible que par son propriétaire.
        args.table.touch(mode=0o600)
        args.table.chmod(0o600)  # touch ne change pas les droits d'un fichier existant
        args.table.write_text(json.dumps(table, ensure_ascii=False, indent=2), encoding="utf-8")
        sys.stdout.write(masque)
    else:
        from anonymiseur_fr.core import Anonymiseur

        table = json.loads(args.table.read_text(encoding="utf-8"))
        sys.stdout.write(Anonymiseur.retablir(texte, table))


if __name__ == "__main__":
    main()
