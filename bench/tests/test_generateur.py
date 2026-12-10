import random
import re
from collections import Counter

import pytest

from anonymiseur_bench import bruit
from anonymiseur_bench import identifiants as ids
from anonymiseur_bench.generateur import GABARITS, generer, lire


@pytest.fixture(scope="module")
def corpus():
    return lire()


def test_corpus_versionne_identique_a_la_generation(corpus):
    assert corpus == generer()


def test_positions_exactes(corpus):
    for d in corpus:
        for e in d["entites"] + d["leurres"]:
            assert d["texte"][e["debut"] : e["fin"]] == e["valeur"]


def test_au_moins_200_occurrences_par_type(corpus):
    occurrences = Counter(e["type"] for d in corpus for e in d["entites"])
    assert min(occurrences.values()) >= 200, occurrences
    assert Counter(d["type_document"] for d in corpus) == dict.fromkeys(GABARITS, 100)


def test_cles_valides_et_leurres_faux_sans_bruit(corpus):
    def chiffres(valeur):
        return re.sub(r"[\s-]", "", valeur)

    propres = [d for d in corpus if not d["bruits"]]
    for d in propres:
        for e in d["entites"]:
            v = chiffres(e["valeur"])
            if e["type"] == "NIR":
                assert ids.cle_nir(v[:13]) == v[13:]
            elif e["type"] == "NUMERO_FISCAL":
                assert ids.cle_numero_fiscal(v[:10]) == v[10:]
            elif e["type"] in ("SIREN", "SIRET", "CARTE_BANCAIRE"):
                assert ids.luhn_valide(v)
        for leurre in d["leurres"]:
            v = chiffres(leurre["valeur"])
            if leurre["type"] == "NIR":
                assert ids.cle_nir(v[:13]) != v[13:]
            elif leurre["type"] == "NUMERO_FISCAL":
                assert ids.cle_numero_fiscal(v[:10]) != v[10:]
            else:
                assert not ids.luhn_valide(v)


def test_bruit_present_et_varie(corpus):
    bruits = Counter(b for d in corpus for b in d["bruits"])
    assert set(bruits) == {"minuscules", "fautes", "coupures", "ocr", "tableau_aplati"}
    assert 0.4 < sum(1 for d in corpus if d["bruits"]) / len(corpus) < 0.6


def test_alterations():
    rng = random.Random(0)
    assert bruit.minuscules("Jean DUPONT", rng) == "jean dupont"
    assert bruit.fautes("12345 67890", rng, taux=1) == "12345 67890"  # les nombres sont laissés à l'OCR
    assert bruit.fautes("Dupont", rng, taux=1) != "Dupont"
    assert bruit.coupures("a b c", rng, taux=1) == "a\nb\nc"
    assert bruit.ocr("10 SOLDE", random.Random(0), taux=1) == "lO 50LDE"
