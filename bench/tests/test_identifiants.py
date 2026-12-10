import random

import pytest

from anonymiseur_bench import identifiants as ids


def test_exemples_officiels():
    assert ids.cle_numero_fiscal("3023217600") == "053"  # exemple DGFiP : 30 23 217 600 053
    assert ids.cle_rib("30006", "00001", "12345678901") == "89"  # IBAN d'exemple FR76 3000 6000 0112 3456 7890 189
    assert ids.cle_iban("FR", "30006000011234567890189") == "76"
    assert ids.luhn_valide("79927398713")  # exemple de la norme ISO/IEC 7812-1
    assert ids.cle_nir("1850578006084") == "91"


@pytest.mark.parametrize("lieu", ["metropole", "corse", "outre-mer", "etranger"])
def test_nir_valides(lieu):
    rng = random.Random(lieu)
    for _ in range(200):
        n = ids.nir(rng, lieu, mois_special=rng.random() < 0.5)
        assert len(n) == 15 and n[0] in "12"
        assert ids.cle_nir(n[:13]) == n[13:]
    assert ids.nir(random.Random(1), "outre-mer")[5:7] == "97"


def test_identifiants_valides():
    rng = random.Random(0)
    for _ in range(500):
        f = ids.numero_fiscal(rng)
        assert len(f) == 13 and f[0] in "0123" and ids.cle_numero_fiscal(f[:10]) == f[10:]

        banque, guichet, compte, cle = ids.rib(rng)
        assert ids.cle_rib(banque, guichet, compte) == cle
        iban = ids.iban_depuis_rib(banque, guichet, compte, cle)
        assert len(iban) == 27 and int("".join(str(int(c, 36)) for c in iban[4:] + iban[:4])) % 97 == 1

        siren = ids.siren(rng)
        siret = ids.siret(rng, siren)
        assert len(siren) == 9 and ids.luhn_valide(siren)
        assert len(siret) == 14 and siret.startswith(siren) and ids.luhn_valide(siret)

        carte = ids.carte_bancaire(rng)
        assert len(carte) == 16 and ids.luhn_valide(carte)

        assert len(ids.bic(rng)) in (8, 11)
        assert len(ids.carte_identite(rng)) in (9, 12)
        assert len(ids.passeport(rng)) == 9


def test_cle_fausse():
    rng = random.Random(0)
    for _ in range(500):
        n = ids.nir(rng)
        faux = ids.avec_cle_fausse(rng, n)
        assert len(faux) == len(n) and ids.cle_nir(faux[:13]) != faux[13:]
        f = ids.numero_fiscal(rng)
        assert ids.cle_numero_fiscal(f[:10]) != ids.avec_cle_fausse(rng, f)[10:]
        assert not ids.luhn_valide(ids.avec_cle_fausse(rng, ids.siren(rng)))
