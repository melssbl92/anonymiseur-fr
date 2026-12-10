import pytest

from anonymiseur_fr.core import Anonymiseur, _nir_valide

# Données factices : NIR à clé valide, IBAN d'exemple officiel.
NIR = "1 85 05 78 006 084 91"
IBAN = "FR76 3000 6000 0112 3456 7890 189"
TEXTE = (
    f"Bonjour, je suis Jean Dupont. Mon numéro de sécurité sociale est {NIR}, "
    f"mon IBAN {IBAN}. J'habite au 12 rue de la Paix, 75002 Paris.\n"
    "Merci de rappeler Jean Dupont."
)


@pytest.fixture(scope="module")
def anon():
    return Anonymiseur()


def test_nir_cle():
    assert _nir_valide(NIR)
    assert not _nir_valide("1 85 05 78 006 084 92")
    assert _nir_valide("2 69 05 2A 004 001 " + f"{97 - 2690519004001 % 97:02d}")  # Corse


def test_masquage_retire_toutes_les_donnees(anon):
    masque, table = anon.masquer(TEXTE)
    for valeur in ("Jean Dupont", NIR, IBAN, "12 rue de la Paix"):
        assert valeur not in masque, masque
    assert {"<PERSON_1>", "<FR_NIR_1>", "<IBAN_CODE_1>", "<FR_ADRESSE_1>"} <= set(table)


def test_meme_valeur_meme_jeton(anon):
    masque, _ = anon.masquer(TEXTE)
    assert masque.count("<PERSON_1>") == 2
    assert "<PERSON_2>" not in masque


def test_aller_retour(anon):
    masque, table = anon.masquer(TEXTE)
    assert Anonymiseur.retablir(masque, table) == TEXTE


def test_retablir_reponse_llm():
    table = {f"<PERSON_{i}>": f"P{i}" for i in range(1, 12)}
    assert Anonymiseur.retablir("<PERSON_1> et <PERSON_10>", table) == "P1 et P10"


def test_nir_invalide_non_masque(anon):
    masque, _ = anon.masquer("Référence dossier 1 85 05 78 006 084 92.")
    assert "<FR_NIR" not in masque


def test_detecter_positions(anon):
    texte = f"NIR {NIR}."
    [r] = anon.detecter(texte)
    assert (r.entity_type, texte[r.start : r.end]) == ("FR_NIR", NIR)
