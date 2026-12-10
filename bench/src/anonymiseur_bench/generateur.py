"""Corpus factice et annoté de documents financiers français.

Les annotations sont exactes par construction : chaque valeur insérée enregistre sa position. Une même graine
et la même version de Faker donnent le même corpus, à l'octet près.
"""

import json
import random
import re
import unicodedata
from datetime import date, timedelta
from pathlib import Path
from typing import Any

from faker import Faker

from anonymiseur_bench import identifiants as ids
from anonymiseur_bench.bruit import ALTERATIONS
from anonymiseur_bench.gabarits import GABARITS

GRAINE = 2026
DOCUMENTS_PAR_TYPE = 100
CORPUS = Path(__file__).parents[2] / "corpus" / "corpus.jsonl"

AVEC_TABLEAU = {"avis_imposition", "releve_bancaire", "bulletin_salaire", "compte_rendu_patrimonial"}
MOIS = "janvier février mars avril mai juin juillet août septembre octobre novembre décembre".split()
CHAMP = re.compile(r"\{(!?)(?:([A-Z_]+):)?(\w+)\}")


def grouper(valeur: str, tailles: list[int], sep: str = " ") -> str:
    morceaux, i = [], 0
    for taille in tailles:
        morceaux.append(valeur[i : i + taille])
        i += taille
    return sep.join(m for m in morceaux if m)


def format_nir(rng: random.Random, n: str) -> str:
    if rng.random() < 0.3:
        return n
    outre_mer = n[5:7] == "97"
    return grouper(n, [1, 2, 2, 3, 2, 3, 2] if outre_mer else [1, 2, 2, 2, 3, 3, 2])


def format_date(rng: random.Random, d: date) -> str:
    return rng.choice(
        [f"{d:%d/%m/%Y}", f"{d.day} {MOIS[d.month - 1]} {d.year}", f"{d:%d.%m.%Y}", f"{d:%d-%m-%Y}", f"{d:%Y-%m-%d}"]
    )


def montant(rng: random.Random, mini: int, maxi: int) -> str:
    return f"{rng.randint(mini, maxi):,}".replace(",", " ") + f",{rng.randrange(100):02d} €"


def sans_accents(texte: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFKD", texte) if not unicodedata.combining(c))


def valeurs(rng: random.Random, fake: Faker) -> dict[str, str]:
    """Toutes les valeurs d'un document : une personne principale (c_ conjoint, x_ conseiller, e1_ e2_ enfants)."""
    v: dict[str, str] = {}

    def jour(debut: int, fin: int) -> date:
        return date(debut, 1, 1) + timedelta(days=rng.randrange((date(fin, 1, 1) - date(debut, 1, 1)).days))

    def personne(p: str, domaine: str) -> None:
        femme = rng.random() < 0.5
        prenom, nom = (fake.first_name_female() if femme else fake.first_name_male()), fake.last_name()
        v.update(
            {
                p + "civ": "Mme" if femme else "M.",
                p + "prenom": prenom,
                p + "nom": nom,
                p + "nom_complet": f"{prenom} {nom}",
                p + "nom_maj": f"{nom.upper()} {prenom}",
                p + "date_naissance": format_date(rng, jour(1935, 2006)),
                p + "telephone": fake.phone_number(),
                p + "cni": ids.carte_identite(rng),
            }
        )
        local = sans_accents(f"{prenom}.{nom}").lower().replace(" ", "").replace("'", "")
        v[p + "email"] = rng.choice([local, local.replace(".", ""), f"{local[0]}.{local.split('.')[-1]}"])
        v[p + "email"] += f"{rng.randint(1, 99) if rng.random() < 0.3 else ''}@{domaine}"

    for p in ("", "c_", "x_", "e1_", "e2_"):
        personne(p, fake.domain_name() if p == "x_" else fake.free_email_domain())

    lieu = rng.choices(["metropole", "corse", "outre-mer", "etranger"], weights=[7, 1, 1, 1])[0]
    nir = ids.nir(rng, lieu, mois_special=rng.random() < 0.05)
    banque, guichet, compte, cle = ids.rib(rng)
    siren = ids.siren(rng)
    siret = ids.siret(rng, siren)
    rue, ville = fake.street_address(), f"{fake.postcode()} {fake.city()}"
    iban = ids.iban_depuis_rib(banque, guichet, compte, cle)

    def espacer() -> bool:
        return rng.random() < 0.7

    def spi(valeur: str) -> str:
        return grouper(valeur, [2, 2, 3, 3, 3]) if espacer() else valeur

    def carte(valeur: str) -> str:
        return grouper(valeur, [4, 4, 4, 4], rng.choice([" ", " ", "-"])) if espacer() else valeur

    v |= {
        "nir": format_nir(rng, nir),
        "leurre_nir": format_nir(rng, ids.avec_cle_fausse(rng, ids.nir(rng))),
        "spi": spi(ids.numero_fiscal(rng)),
        "c_spi": spi(ids.numero_fiscal(rng)),
        "leurre_spi": spi(ids.avec_cle_fausse(rng, ids.numero_fiscal(rng))),
        "iban": grouper(iban, [4] * 7) if espacer() else iban,
        "rib": f"{banque} {guichet} {compte} {cle}",
        "bic": ids.bic(rng),
        "carte": carte(ids.carte_bancaire(rng)),
        "leurre_carte": carte(ids.avec_cle_fausse(rng, ids.carte_bancaire(rng))),
        "siren": grouper(siren, [3, 3, 3]) if espacer() else siren,
        "siret": grouper(siret, [3, 3, 3, 5]) if espacer() else siret,
        "leurre_siren": ids.avec_cle_fausse(rng, ids.siren(rng)),
        "passeport": ids.passeport(rng),
        "adresse": f"{rue}, {ville}",
        "adresse_2l": f"{rue}\n{ville}",
        # Valeurs non annotées : contexte réaliste qui ne désigne personne.
        "annee_avis": "2026",
        "annee_revenus": "2025",
        "numero_fip": "".join(rng.choices("0123456789", k=10)),
        "banque": f"Banque {fake.last_name()}",
        "cabinet": f"Cabinet {fake.last_name()}{rng.choice(['', ' & Associés', ' Conseil'])}",
        "ville_cabinet": fake.city(),
        "ville_sip": fake.city(),
        "ville_naissance": fake.city(),
        "entreprise": fake.company(),
        "commerce": fake.company().upper(),
        "profession": fake.job(),
        "origine_fonds": rng.choice(["revenus professionnels", "héritage", "cession d'entreprise", "épargne"]),
        "regime": rng.choice(["communauté réduite aux acquêts", "séparation de biens"]),
        "matricule": f"MAT-{rng.randint(1, 9999):04d}",
        "naf": f"{rng.randint(1000, 9999)}{rng.choice('ABCZ')}",
        "convention": rng.choice(["Syntec (IDCC 1486)", "Commerce de gros (IDCC 573)", "Banque (IDCC 2120)"]),
        "periode": f"{rng.choice(MOIS)} 2026",
        "objet_email": rng.choice(["Pièces pour mon dossier", "Question sur mon compte", "Suite à notre échange"]),
        "phrase_email": rng.choice(
            [
                "Suite à notre rendez-vous, je vous transmets les informations demandées.",
                "Je reviens vers vous concernant le dossier de financement.",
                "Pourriez-vous mettre à jour mon dossier avec les éléments ci-dessous ?",
            ]
        ),
        "parts": rng.choice(["1", "1,5", "2", "2,5", "3"]),
        "taux_horaire": f"{rng.randint(12, 60)},{rng.randrange(100):02d}",
        "taux_pas": f"{rng.randint(0, 25)},{rng.randrange(10)} %",
    }
    for champ, (mini, maxi) in {
        "revenu": (18_000, 250_000),
        "revenu_imposable": (15_000, 220_000),
        "impot": (0, 60_000),
        "prelevements": (0, 9_000),
        "montant": (50, 5_000),
        "montant_2": (20, 1_500),
        "montant_3": (5, 300),
        "montant_4": (50, 3_000),
        "solde": (100, 40_000),
        "patrimoine": (50_000, 5_000_000),
        "honoraires": (1_200, 15_000),
        "salaire_brut": (1_800, 12_000),
        "cotisation": (100, 800),
        "csg": (100, 800),
        "net": (1_400, 9_000),
        "net_paye": (1_300, 8_000),
        "pas": (0, 2_000),
        "bien": (150_000, 1_500_000),
        "assurance_vie": (10_000, 800_000),
        "pea": (0, 150_000),
        "epargne": (1_000, 200_000),
        "revenu_foncier": (3_000, 60_000),
    }.items():
        v[champ] = montant(rng, mini, maxi)
    debut = jour(2024, 2026)
    v["date_debut"], v["date_fin"] = f"{debut:%d/%m/%Y}", f"{debut + timedelta(days=30):%d/%m/%Y}"
    for champ in ("date_operation", "date_validite", "date_cloture", "date_entree", "date_rdv"):
        v[champ] = f"{jour(2015, 2030):%d/%m/%Y}"
    return v


def assembler(gabarit: str, v: dict[str, str], alterations: list[str], rng: random.Random) -> dict[str, Any]:
    texte = ""
    entites: list[dict[str, Any]] = []
    leurres: list[dict[str, Any]] = []

    def ajouter(morceau: str) -> tuple[int, int]:
        nonlocal texte
        for nom in alterations:
            morceau = ALTERATIONS[nom](morceau, rng)
        debut = len(texte)
        texte += morceau
        return debut, len(texte)

    fin_precedente = 0
    for champ in CHAMP.finditer(gabarit):
        ajouter(gabarit[fin_precedente : champ.start()])
        leurre, type_, nom = champ.groups()
        debut, fin = ajouter(v[nom])
        if type_:
            (leurres if leurre else entites).append(
                {"debut": debut, "fin": fin, "type": type_, "valeur": texte[debut:fin]}
            )
        fin_precedente = champ.end()
    ajouter(gabarit[fin_precedente:])
    return {"texte": texte, "entites": entites, "leurres": leurres}


def generer(documents_par_type: int = DOCUMENTS_PAR_TYPE, graine: int = GRAINE) -> list[dict[str, Any]]:
    fake = Faker("fr_FR")
    corpus = []
    for type_document, gabarit in GABARITS.items():
        for i in range(documents_par_type):
            rng = random.Random(f"{graine}-{type_document}-{i}")
            fake.seed_instance(rng.getrandbits(64))
            possibles = [*ALTERATIONS, *(["tableau_aplati"] if type_document in AVEC_TABLEAU else [])]
            bruits = sorted(rng.sample(possibles, rng.randint(1, 3))) if rng.random() < 0.5 else []
            v = valeurs(rng, fake)
            texte = gabarit(rng, "tableau_aplati" in bruits)
            alterations = [b for b in bruits if b in ALTERATIONS]
            corpus.append(
                {"id": f"{type_document}-{i:03d}", "type_document": type_document, "bruits": bruits}
                | assembler(texte, v, alterations, rng)
            )
    return corpus


def ecrire(corpus: list[dict[str, Any]], chemin: Path = CORPUS) -> None:
    chemin.parent.mkdir(parents=True, exist_ok=True)
    with chemin.open("w", encoding="utf-8") as f:
        for document in corpus:
            f.write(json.dumps(document, ensure_ascii=False) + "\n")


def lire(chemin: Path = CORPUS) -> list[dict[str, Any]]:
    with chemin.open(encoding="utf-8") as f:
        return [json.loads(ligne) for ligne in f]
