"""GDPR Pseudonymizer, détection automatique seule : HybridDetector() par défaut (spaCy fr_core_news_lg, motifs
et dictionnaires français), detect_entities(texte). L'outil est conçu avec une validation humaine obligatoire ;
on mesure ici la détection avant cette validation, celle qu'utilise son mode batch parallèle. Il ne cherche
que les personnes, lieux et organisations : LOCATION compte comme adresse, ORG comme AUTRE."""

NOM = "GDPR Pseudonymizer"
PAQUET = "gdpr-pseudonymizer"
TYPES = {"PERSON": "PERSONNE", "LOCATION": "ADRESSE"}


def charger():
    from gdpr_pseudonymizer.nlp.hybrid_detector import HybridDetector

    detecteur = HybridDetector()
    return lambda texte: [
        (e.start_pos, e.end_pos, TYPES.get(e.entity_type, "AUTRE")) for e in detecteur.detect_entities(texte)
    ]
