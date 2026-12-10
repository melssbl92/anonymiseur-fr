"""PrivAiTe, moteur de détection utilisé comme bibliothèque, sans le proxy : PIIEngine(PIIConfig()), donc le
préréglage par défaut « onnx » et les langues par défaut ["fr", "en"] (le français est la langue de détection).
Positions : PIIEngine.inspect_text, documentée comme correspondant exactement à ce qui serait remplacé.
GOV_ID et FINANCIAL regroupent plusieurs de nos types (NIR, carte d'identité… ; IBAN, RIB…) : ils comptent
comme AUTRE."""

NOM = "PrivAiTe"
PAQUET = "privaite"
TYPES = {
    "PERSON": "PERSONNE",
    "EMAIL_ADDRESS": "EMAIL",
    "PHONE_NUMBER": "TELEPHONE",
    "IBAN_CODE": "IBAN",
    "CREDIT_CARD": "CARTE_BANCAIRE",
    "FR_NIR": "NIR",
    "PER": "PERSONNE",
    "DATE_OF_BIRTH": "DATE_NAISSANCE",
    "DATE_TIME": "DATE_NAISSANCE",
    "DATE": "DATE_NAISSANCE",
    "LOCATION": "ADRESSE",
    "LOC": "ADRESSE",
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
