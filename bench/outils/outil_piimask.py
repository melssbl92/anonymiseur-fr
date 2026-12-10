"""piimask, Anonymizer() par défaut, positions de Anonymizer.detect (motifs et clés de contrôle, sans modèle)."""

NOM = "piimask"
PAQUET = "piimask"
TYPES = {"EMAIL": "EMAIL", "PHONE": "TELEPHONE", "IBAN": "IBAN", "CREDIT_CARD": "CARTE_BANCAIRE"}


def charger():
    from piimask import Anonymizer

    anonymizer = Anonymizer()
    return lambda texte: [(d.start, d.end, TYPES.get(d.entity_type, "AUTRE")) for d in anonymizer.detect(texte)]
