"""Presidio (presidio-analyzer), configuration par défaut pour le français : AnalyzerEngine avec spaCy
fr_core_news_md et les détecteurs prédéfinis chargés pour « fr », analyze(texte, language="fr") sans seuil ni
liste d'entités. DATE_TIME compte comme date de naissance et LOCATION comme adresse (correspondance la plus
favorable) ; les autres types (ORGANIZATION, NRP, URL…) comptent comme AUTRE."""

NOM = "Presidio"
PAQUET = "presidio-analyzer"
TYPES = {
    "PERSON": "PERSONNE",
    "EMAIL_ADDRESS": "EMAIL",
    "PHONE_NUMBER": "TELEPHONE",
    "IBAN_CODE": "IBAN",
    "CREDIT_CARD": "CARTE_BANCAIRE",
    "DATE_TIME": "DATE_NAISSANCE",
    "LOCATION": "ADRESSE",
}


def charger():
    from presidio_analyzer import AnalyzerEngine
    from presidio_analyzer.nlp_engine import NlpEngineProvider

    nlp = NlpEngineProvider(
        nlp_configuration={"nlp_engine_name": "spacy", "models": [{"lang_code": "fr", "model_name": "fr_core_news_md"}]}
    ).create_engine()
    moteur = AnalyzerEngine(nlp_engine=nlp, supported_languages=["fr"])
    return lambda texte: sorted(
        {(r.start, r.end, TYPES.get(r.entity_type, "AUTRE")) for r in moteur.analyze(texte, language="fr")}
    )
