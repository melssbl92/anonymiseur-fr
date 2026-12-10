"""anonymiseur-fr, version du dépôt, configuration par défaut : Anonymiseur() (seuil 0,4, spaCy fr_core_news_md),
positions rendues par Anonymiseur.detecter, c'est-à-dire exactement ce que masquer remplace."""

NOM = "anonymiseur-fr"
PAQUET = "anonymiseur-fr"
TYPES = {"PERSON": "PERSONNE", "IBAN_CODE": "IBAN", "FR_NIR": "NIR", "FR_ADRESSE": "ADRESSE"}


def charger():
    from anonymiseur_fr import Anonymiseur

    anonymiseur = Anonymiseur()
    return lambda texte: [(r.start, r.end, TYPES.get(r.entity_type, "AUTRE")) for r in anonymiseur.detecter(texte)]
