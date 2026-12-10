"""PrivAiTe, moteur de détection utilisé comme bibliothèque, sans le proxy : PIIEngine(PIIConfig()), donc le
préréglage par défaut « onnx » et les langues par défaut ["fr", "en"] (le français est la langue de détection).
Positions : PIIEngine.inspect_text, documentée comme correspondant exactement à ce qui serait remplacé."""

NOM = "PrivAiTe"
PAQUET = "privaite"
TYPES = {
    "PERSON": "PERSONNE",
    "EMAIL_ADDRESS": "EMAIL",
    "PHONE_NUMBER": "TELEPHONE",
    "IBAN_CODE": "IBAN",
    "CREDIT_CARD": "CARTE_BANCAIRE",
    "FR_NIR": "NIR",
    "DATE_TIME": "DATE_NAISSANCE",
    "LOCATION": "ADRESSE",
    "ADDRESS": "ADRESSE",
}


def charger():
    import asyncio

    from privaite.config.schema import PIIConfig
    from privaite.pii.engine import PIIEngine

    boucle = asyncio.new_event_loop()
    moteur = PIIEngine(PIIConfig())
    boucle.run_until_complete(moteur.initialize())
    boucle.run_until_complete(moteur.warmup())
    return lambda texte: [
        (e.start, e.end, TYPES.get(e.entity_type, "AUTRE"))
        for e in boucle.run_until_complete(moteur.inspect_text(texte))
    ]
