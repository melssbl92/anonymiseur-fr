"""Identifiants français factices, à clé valide, calculés d'après leur spécification.

Chaque générateur rend la forme compacte ; la mise en forme (espaces, groupes) est choisie par les gabarits.
"""

import random
import string


def cle_nir(corps: str) -> str:
    """INSEE : clé = 97 - (13 premiers chiffres mod 97), Corse 2A -> 19 et 2B -> 18."""
    return f"{97 - int(corps.replace('2A', '19').replace('2B', '18')) % 97:02d}"


def cle_numero_fiscal(dix_premiers: str) -> str:
    """DGFiP, « Règles de vérification de l'algorithme du numéro SPI » : 10 premiers chiffres mod 511, sur 3 chiffres."""
    return f"{int(dix_premiers) % 511:03d}"


def cle_rib(banque: str, guichet: str, compte: str) -> str:
    """Clé RIB : 97 - ((89 x banque + 15 x guichet + 3 x compte) mod 97), compte numérique."""
    return f"{97 - (89 * int(banque) + 15 * int(guichet) + 3 * int(compte)) % 97:02d}"


def cle_iban(pays: str, bban: str) -> str:
    """ISO 13616 : 98 - (BBAN + pays + "00", lettres converties A=10..Z=35) mod 97."""
    chiffres = "".join(str(int(c, 36)) for c in bban + pays + "00")
    return f"{98 - int(chiffres) % 97:02d}"


def chiffre_luhn(charge: str) -> str:
    """Chiffre qui rend charge + chiffre valide pour Luhn (ISO/IEC 7812-1)."""
    total = 0
    for i, c in enumerate(reversed(charge)):
        d = int(c) * (2 if i % 2 == 0 else 1)
        total += d - 9 if d > 9 else d
    return str(-total % 10)


def luhn_valide(nombre: str) -> bool:
    return chiffre_luhn(nombre[:-1]) == nombre[-1]


def _chiffres(rng: random.Random, n: int) -> str:
    return "".join(rng.choices(string.digits, k=n))


def nir(rng: random.Random, lieu: str = "metropole", mois_special: bool = False) -> str:
    """15 caractères : sexe, année, mois, lieu de naissance (5), ordre (3), clé (2)."""
    sexe = rng.choice("12")
    annee = f"{rng.randrange(100):02d}"
    # AMUE, d'après l'INSEE : 20 à 42 et 50 et plus quand l'état civil est incomplet. À confirmer sur la doc INSEE.
    mois = f"{rng.choice([*range(20, 43), *range(50, 100)]) if mois_special else rng.randint(1, 12):02d}"
    if lieu == "corse":
        naissance = rng.choice(["2A", "2B"]) + f"{rng.randint(1, 366):03d}"
    elif lieu == "outre-mer":
        naissance = f"{rng.randint(971, 976)}{rng.randint(1, 99):02d}"
    elif lieu == "etranger":
        naissance = f"99{rng.randint(100, 499)}"
    else:
        departement = rng.choice([d for d in range(1, 96) if d != 20])
        naissance = f"{departement:02d}{rng.randint(1, 990):03d}"
    corps = sexe + annee + mois + naissance + f"{rng.randint(1, 999):03d}"
    return corps + cle_nir(corps)


def numero_fiscal(rng: random.Random) -> str:
    dix = rng.choice("0123") + _chiffres(rng, 9)
    return dix + cle_numero_fiscal(dix)


def rib(rng: random.Random) -> tuple[str, str, str, str]:
    banque, guichet, compte = _chiffres(rng, 5), _chiffres(rng, 5), _chiffres(rng, 11)
    return banque, guichet, compte, cle_rib(banque, guichet, compte)


def iban_depuis_rib(banque: str, guichet: str, compte: str, cle: str) -> str:
    bban = banque + guichet + compte + cle
    return "FR" + cle_iban("FR", bban) + bban


def siren(rng: random.Random) -> str:
    charge = rng.choice("123456789") + _chiffres(rng, 7)
    return charge + chiffre_luhn(charge)


def siret(rng: random.Random, siren_: str) -> str:
    charge = siren_ + f"{rng.randint(1, 999):04d}"
    return charge + chiffre_luhn(charge)


def bic(rng: random.Random) -> str:
    lettres = string.ascii_uppercase
    agence = rng.choice(["XXX", "", "".join(rng.choices(lettres + string.digits, k=3))])
    return "".join(rng.choices(lettres, k=4)) + "FR" + "".join(rng.choices(lettres + string.digits, k=2)) + agence


def carte_bancaire(rng: random.Random) -> str:
    charge = rng.choice(["4", "51", "52", "53", "54", "55"])
    charge += _chiffres(rng, 15 - len(charge))
    return charge + chiffre_luhn(charge)


def carte_identite(rng: random.Random) -> str:
    """Sans clé publique : 9 caractères alphanumériques (carte de 2021) ou 12 chiffres (ancienne carte)."""
    if rng.random() < 0.6:
        return "".join(rng.choices(string.ascii_uppercase + string.digits, k=9))
    return _chiffres(rng, 12)


def passeport(rng: random.Random) -> str:
    """Sans clé publique : 2 chiffres, 2 lettres, 5 chiffres."""
    return _chiffres(rng, 2) + "".join(rng.choices(string.ascii_uppercase, k=2)) + _chiffres(rng, 5)


def avec_cle_fausse(rng: random.Random, valeur: str) -> str:
    """Même forme, dernier chiffre changé : la clé (mod 97, mod 511 ou Luhn) devient fausse."""
    return valeur[:-1] + str((int(valeur[-1]) + rng.randint(1, 9)) % 10)
