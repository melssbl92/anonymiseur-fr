"""LLM Guard, scanner Anonymize dans sa configuration par défaut : Anonymize(Vault()), donc language="en"
(le scanner n'accepte que "en" et "zh"), modèle Isotonic/deberta-v3-base_finetuned_ai4privacy_v2, seuil 0,5,
entités et motifs par défaut. Positions : celles que scan() remplace, obtenues en rejouant ses étapes de
détection (analyze, résolution des conflits, fusion des entités séparées par des espaces)."""

NOM = "LLM Guard"
PAQUET = "llm-guard"
TYPES = {
    "PERSON": "PERSONNE",
    "EMAIL_ADDRESS": "EMAIL",
    "EMAIL_ADDRESS_RE": "EMAIL",
    "PHONE_NUMBER": "TELEPHONE",
    "IBAN_CODE": "IBAN",
    "CREDIT_CARD": "CARTE_BANCAIRE",
    "CREDIT_CARD_RE": "CARTE_BANCAIRE",
}


def charger():
    from llm_guard.input_scanners import Anonymize
    from llm_guard.vault import Vault

    scanner = Anonymize(Vault())

    def detecter(texte):
        resultats = scanner._analyzer.analyze(
            text=Anonymize.remove_single_quotes(texte),
            language=scanner._language,
            entities=scanner._entity_types,
            allow_list=scanner._allowed_names,
            score_threshold=scanner._threshold,
        )
        resultats = scanner._remove_conflicts_and_get_text_manipulation_data(resultats)
        resultats = scanner._merge_entities_with_whitespace_between(texte, resultats)
        return [(r.start, r.end, TYPES.get(r.entity_type, "AUTRE")) for r in resultats]

    return detecter
