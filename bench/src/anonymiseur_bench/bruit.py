"""Altérations réalistes d'un texte extrait de PDF ou saisi vite.

Chacune agit sur un seul segment (texte libre ou valeur annotée) : les positions des entités se recalculent à l'assemblage.
"""

import random

# Confusions classiques des moteurs d'OCR sur une police d'imprimante.
OCR_LETTRES = {"O": "0", "o": "0", "l": "1", "I": "1", "S": "5", "B": "8", "e": "c", "é": "e", "è": "e"}
OCR_CHIFFRES = {"0": "O", "1": "l", "5": "S", "8": "B"}


def minuscules(texte: str, rng: random.Random) -> str:
    return texte.lower()


def fautes(texte: str, rng: random.Random, taux: float = 0.06) -> str:
    """Inverse deux lettres voisines ou en oublie une, dans une partie des mots de plus de 3 lettres."""
    mots = texte.split(" ")
    for i, mot in enumerate(mots):
        if len(mot) > 3 and mot.isalpha() and rng.random() < taux:
            j = rng.randrange(len(mot) - 1)
            mots[i] = mot[:j] + mot[j + 1] + mot[j] + mot[j + 2 :] if rng.random() < 0.5 else mot[:j] + mot[j + 1 :]
    return " ".join(mots)


def coupures(texte: str, rng: random.Random, taux: float = 0.04) -> str:
    """Retours à la ligne au milieu des phrases et des valeurs, comme une extraction de PDF à colonnes étroites."""
    return "".join("\n" if c == " " and rng.random() < taux else c for c in texte)


def ocr(texte: str, rng: random.Random, taux: float = 0.03) -> str:
    sortie = texte.replace("rn", "m") if rng.random() < 0.5 else texte
    return "".join((OCR_LETTRES.get(c) or OCR_CHIFFRES.get(c) or c) if rng.random() < taux else c for c in sortie)


ALTERATIONS = {"minuscules": minuscules, "fautes": fautes, "coupures": coupures, "ocr": ocr}
