"""Base de motifs écrite pour ce benchmark : une expression régulière par format, sans clé de contrôle, sans
contexte ni modèle (donc ni noms ni adresses), insensible à la casse ; en cas de chevauchement, la plus longue
détection l'emporte. Elle mesure ce que la seule forme d'un identifiant permet, et donc ce qu'apporte la clé."""

import re

NOM = "Motifs seuls"
PAQUET = "anonymiseur-bench"
MOIS = "janvier|février|mars|avril|mai|juin|juillet|août|septembre|octobre|novembre|décembre"
MOTIFS = {
    "NIR": r"\b[12](?: ?[0-9AB]){14}\b",
    "NUMERO_FISCAL": r"\b[0-3](?: ?\d){12}\b",
    "IBAN": r"\bFR\d{2}(?: ?[0-9A-Z]{4}){5} ?[0-9A-Z]{3}\b",
    "RIB": r"\b\d{5} \d{5} [0-9A-Z]{11} \d{2}\b",
    "SIRET": r"\b\d{3} ?\d{3} ?\d{3} ?\d{5}\b",
    "SIREN": r"\b\d{3} ?\d{3} ?\d{3}\b",
    "CARTE_BANCAIRE": r"\b\d{4}[ -]?\d{4}[ -]?\d{4}[ -]?\d{4}\b",
    "BIC": r"\b[A-Z]{4}FR[A-Z0-9]{2}(?:[A-Z0-9]{3})?\b",
    "EMAIL": r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b",
    "TELEPHONE": r"(?:\+33 ?(?:\(0\) ?)?|\b0)[1-9](?:[ .-]?\d{2}){4}\b",
    "DATE_NAISSANCE": rf"\b\d{{1,2}}[/.-]\d{{1,2}}[/.-]\d{{4}}\b|\b\d{{4}}-\d{{2}}-\d{{2}}\b|\b\d{{1,2}} (?:{MOIS}) \d{{4}}\b",
    "PASSEPORT": r"\b\d{2}[A-Z]{2}\d{5}\b",
    "CARTE_IDENTITE": r"\b(?=[A-Z0-9]*\d)[A-Z0-9]{9}\b|\b\d{12}\b",
}
COMPILES = {t: re.compile(m, re.IGNORECASE) for t, m in MOTIFS.items()}


def charger():
    def detecter(texte):
        candidats = [(m.start(), m.end(), t) for t, motif in COMPILES.items() for m in motif.finditer(texte)]
        gardes = []
        for c in sorted(candidats, key=lambda c: c[0] - c[1]):
            if all(c[1] <= g[0] or c[0] >= g[1] for g in gardes):
                gardes.append(c)
        return sorted(gardes)

    return detecter
