# anonymiseur-fr

Masque les données personnelles françaises d'un texte avant de l'envoyer à un LLM, puis rétablit les vraies valeurs dans la réponse.

Détecte : noms de personnes (spaCy `fr_core_news_md`), IBAN, numéros de sécurité sociale (NIR, clé vérifiée), adresses postales. Basé sur Microsoft Presidio.

## Installation

```bash
uv sync
```

## Utilisation

```bash
echo "Jean Dupont, IBAN FR76 3000 6000 0112 3456 7890 189" | uv run anonymiseur-fr masquer --table client.table.json
# <PERSON_1>, IBAN <IBAN_CODE_1>

echo "Bonjour <PERSON_1>" | uv run anonymiseur-fr retablir --table client.table.json
# Bonjour Jean Dupont
```

En Python :

```python
from anonymiseur_fr import Anonymiseur

a = Anonymiseur()
masque, table = a.masquer(texte)
reponse = appeler_llm(masque)
print(Anonymiseur.retablir(reponse, table))
```

La table de correspondance contient les vraies données : ne la commitez pas (`*.table.json` est ignoré).

## Tests

```bash
uv run pytest
```
