"""veil-pii, Masker() par défaut, positions de Masker.find_entities (motifs et clés de contrôle, sans modèle)."""

NOM = "veil-pii"
PAQUET = "veil-pii"
TYPES = {
    "EMAIL": "EMAIL",
    "PHONE": "TELEPHONE",
    "IBAN": "IBAN",
    "CARD": "CARTE_BANCAIRE",
    "DOB": "DATE_NAISSANCE",
    "PERSON": "PERSONNE",
    "ADDRESS": "ADRESSE",
    "LOCATION": "ADRESSE",
}


def charger():
    from veil import Masker

    masker = Masker()
    return lambda texte: [
        (e.span.start, e.span.end, TYPES.get(e.type.name, "AUTRE")) for e in masker.find_entities(texte)
    ]
