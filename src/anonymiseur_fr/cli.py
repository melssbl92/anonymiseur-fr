"""anonymiseur-fr masquer --table t.json < in.txt > out.txt
anonymiseur-fr retablir --table t.json < reponse.txt"""

import argparse
import json
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> None:
    p = argparse.ArgumentParser(prog="anonymiseur-fr", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    for cmd in ("masquer", "retablir"):
        sub.add_parser(cmd).add_argument("--table", type=Path, required=True, help="fichier JSON jeton -> valeur")
    args = p.parse_args(argv)
    texte = sys.stdin.read()

    if args.cmd == "masquer":
        from anonymiseur_fr.core import Anonymiseur  # import tardif : charger spaCy coûte ~2 s

        masque, table = Anonymiseur().masquer(texte)
        # La table contient les vraies données : on ne la crée lisible que par son propriétaire.
        args.table.touch(mode=0o600)
        args.table.write_text(json.dumps(table, ensure_ascii=False, indent=2), encoding="utf-8")
        sys.stdout.write(masque)
    else:
        from anonymiseur_fr.core import Anonymiseur

        table = json.loads(args.table.read_text(encoding="utf-8"))
        sys.stdout.write(Anonymiseur.retablir(texte, table))


if __name__ == "__main__":
    main()
