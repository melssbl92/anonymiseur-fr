"""Masquage réversible des données personnelles françaises."""

import spacy
from presidio_analyzer import AnalyzerEngine, Pattern, PatternRecognizer, RecognizerRegistry, RecognizerResult
from presidio_analyzer.nlp_engine import NlpEngineProvider
from presidio_analyzer.predefined_recognizers import IbanRecognizer, SpacyRecognizer

ENTITES = ["PERSON", "IBAN_CODE", "FR_NIR", "FR_ADRESSE"]
MODELE_SPACY = "fr_core_news_md"


class ModeleAbsentError(RuntimeError):
    pass


def _nir_valide(nir: str) -> bool:
    """Clé de contrôle du NIR : 97 - (13 premiers chiffres mod 97). Corse : 2A -> 19, 2B -> 18."""
    n = nir.replace(" ", "").upper()
    corps = n[:13].replace("2A", "19").replace("2B", "18")
    return corps.isdigit() and n[13:].isdigit() and 97 - int(corps) % 97 == int(n[13:])


class NirRecognizer(PatternRecognizer):
    def __init__(self) -> None:
        super().__init__(
            supported_entity="FR_NIR",
            supported_language="fr",
            patterns=[Pattern("nir", r"\b[12] ?\d{2} ?(?:0[1-9]|1[0-2]) ?(?:\d{2}|2[AB]) ?\d{3} ?\d{3} ?\d{2}\b", 0.5)],
            context=["sécurité sociale", "sécu", "nir", "insee"],
        )

    def validate_result(self, pattern_text: str) -> bool:
        return _nir_valide(pattern_text)


class AdresseRecognizer(PatternRecognizer):
    # shortcut: regex sur les voies courantes, rate les lieux-dits et adresses sans numéro ; passer à un modèle NER dédié si besoin
    VOIES = r"(?:rue|avenue|av\.|boulevard|bd|place|allée|impasse|chemin|route|quai|cours|square)"

    def __init__(self) -> None:
        super().__init__(
            supported_entity="FR_ADRESSE",
            supported_language="fr",
            patterns=[
                Pattern(
                    "adresse",
                    rf"\b\d{{1,4}}(?: ?(?:bis|ter))?,? {self.VOIES} [^\n,]{{2,60}}?(?:,? \d{{5}} [A-ZÉÈ][\w\-' ]+?)?(?=[\n,.;]|$)",
                    0.6,
                )
            ],
        )


def _analyseur() -> AnalyzerEngine:
    # Sans cette vérification, Presidio installerait le modèle en silence (pip install au premier appel).
    if not spacy.util.is_package(MODELE_SPACY):
        raise ModeleAbsentError(
            f"Modèle spaCy {MODELE_SPACY} absent. Installez-le avec : anonymiseur-fr telecharger-modele"
        )
    nlp = NlpEngineProvider(
        nlp_configuration={"nlp_engine_name": "spacy", "models": [{"lang_code": "fr", "model_name": MODELE_SPACY}]}
    ).create_engine()
    # Registre explicite : les recognizers par défaut de Presidio sont déclarés pour l'anglais.
    registre = RecognizerRegistry(
        recognizers=[
            SpacyRecognizer(supported_language="fr", supported_entities=["PERSON"]),
            IbanRecognizer(supported_language="fr"),
            NirRecognizer(),
            AdresseRecognizer(),
        ],
        supported_languages=["fr"],
    )
    return AnalyzerEngine(nlp_engine=nlp, registry=registre, supported_languages=["fr"])


def _sans_chevauchement(resultats: list[RecognizerResult]) -> list[RecognizerResult]:
    """Garde le meilleur score (puis le plus long) quand deux détections se chevauchent."""
    gardes: list[RecognizerResult] = []
    for r in sorted(resultats, key=lambda r: (-r.score, -(r.end - r.start))):
        if all(r.end <= g.start or r.start >= g.end for g in gardes):
            gardes.append(r)
    return sorted(gardes, key=lambda r: r.start)


class Anonymiseur:
    def __init__(self, seuil: float = 0.4):
        self.seuil = seuil
        self._moteur = _analyseur()

    def detecter(self, texte: str) -> list[RecognizerResult]:
        """Données personnelles trouvées, sans chevauchement, dans l'ordre du texte : ce que masquer remplace."""
        resultats = self._moteur.analyze(texte, language="fr", entities=ENTITES, score_threshold=self.seuil)
        return _sans_chevauchement(resultats)

    def masquer(self, texte: str) -> tuple[str, dict[str, str]]:
        """Remplace chaque donnée par <TYPE_n>. Une même valeur reçoit toujours le même jeton."""
        table: dict[str, str] = {}
        jeton_de: dict[tuple[str, str], str] = {}
        morceaux, pos = [], 0
        for r in self.detecter(texte):
            valeur = texte[r.start : r.end]
            cle = (r.entity_type, valeur)
            if cle not in jeton_de:
                n = sum(1 for t, _ in jeton_de if t == r.entity_type) + 1
                jeton_de[cle] = f"<{r.entity_type}_{n}>"
                table[jeton_de[cle]] = valeur
            morceaux += [texte[pos : r.start], jeton_de[cle]]
            pos = r.end
        morceaux.append(texte[pos:])
        return "".join(morceaux), table

    @staticmethod
    def retablir(texte: str, table: dict[str, str]) -> str:
        # Les plus longs d'abord, pour que <PERSON_1> ne casse pas <PERSON_10>.
        for jeton in sorted(table, key=len, reverse=True):
            texte = texte.replace(jeton, table[jeton])
        return texte
