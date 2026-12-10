# anonymiseur-fr

[Version française](README.fr.md)

Pseudonymises French personal data in a text before it is sent to an LLM, then restores the real values in the LLM's answer.

Built for teams that want an external LLM to summarise a client file, draft a letter or sort emails without sending it personal data (GDPR, professional secrecy).

```
Jean Dupont habite 12 rue de la Paix, 75002 Paris. IBAN FR76 3000 6000 0112 3456 7890 189.
        ↓ masquer
<PERSON_1> habite <FR_ADRESSE_1>. IBAN <IBAN_CODE_1>.
        ↓ LLM
Courrier pour <PERSON_1> : nous confirmons le prélèvement sur <IBAN_CODE_1>.
        ↓ retablir
Courrier pour Jean Dupont : nous confirmons le prélèvement sur FR76 3000 6000 0112 3456 7890 189.
```

This is **pseudonymisation** in the sense of GDPR Art. 4(5), not anonymisation: whoever holds the mapping table can restore the data. The masked text is still personal data; it just no longer reveals it to the LLM.

## Detected data

| Token | Data | Method |
| --- | --- | --- |
| `<PERSON_n>` | Person name | spaCy NER `fr_core_news_md` |
| `<IBAN_CODE_n>` | IBAN | Pattern + check key (Presidio) |
| `<FR_NIR_n>` | French social security number (NIR) | Pattern + mod-97 check key, Corsica 2A/2B included |
| `<FR_ADRESSE_n>` | Postal address | Pattern: number + street type, postcode and city optional |

The same value always gets the same token, so the LLM understands that two mentions refer to the same person. A NIR or IBAN with a wrong check key is not masked, which avoids masking case numbers.

## Installation

Python 3.11 to 3.14, the versions supported by presidio-analyzer.

```bash
pip install git+https://github.com/melssbl92/anonymiseur-fr
anonymiseur-fr telecharger-modele
```

The second command downloads the French spaCy model `fr_core_news_md` (62 MB installed, LGPL-LR license, distributed separately from this package). It is the only step that needs the network: anonymiseur-fr never downloads anything on its own, and raises `ModeleAbsentError` if the model is missing.

In a uv project, add the model to your own dependencies instead, otherwise `uv sync` removes it:

```bash
uv add "fr-core-news-md @ https://github.com/explosion/spacy-models/releases/download/fr_core_news_md-3.8.0/fr_core_news_md-3.8.0-py3-none-any.whl"
```

## Usage

### Command line

```bash
echo "Jean Dupont, IBAN FR76 3000 6000 0112 3456 7890 189" | anonymiseur-fr masquer --table client.table.json
# <PERSON_1>, IBAN <IBAN_CODE_1>

echo "Bonjour <PERSON_1>" | anonymiseur-fr retablir --table client.table.json
# Bonjour Jean Dupont
```

The table holds the real data. It is written readable by its owner only (`600`).

### Python

```python
from anonymiseur_fr import Anonymiseur

a = Anonymiseur()
masque, table = a.masquer(texte)
reponse = appeler_llm(masque)
print(Anonymiseur.retablir(reponse, table))
```

### HTTP API

```bash
uvicorn anonymiseur_fr.api:app
```

| Route | Input | Output |
| --- | --- | --- |
| `POST /masquer` | `{"texte": "..."}` | `{"texte": "...", "table": {"<PERSON_1>": "Jean Dupont"}}` |
| `POST /retablir` | `{"texte": "...", "table": {...}}` | `{"texte": "..."}` |
| `GET /sante` | | `{"statut": "ok"}` |

The API is stateless: the server keeps neither the text nor the table, the client holds the table between the two calls. Texts are limited to 100,000 characters. Interactive docs at `http://127.0.0.1:8000/docs`. The API has no authentication: run it on a trusted network only.

## Limitations

- **Names**: detection depends on the spaCy model. Rare, lowercase or misspelled names can slip through. Review the masked text before sending it.
- **Addresses**: only addresses with a number and a common street type (rue, avenue, boulevard…) are detected. Localities without a street and PO boxes are not.
- **Not covered yet**: emails, phone numbers, dates of birth, tax numbers.
- The LLM must copy tokens verbatim. If it changes them (`<Person_1>`), they are not restored.
- If the source text already contains a string shaped like a token (`<PERSON_1>`), restoration replaces it too.

## Development

See [CONTRIBUTING.md](CONTRIBUTING.md). To report a leak: [SECURITY.md](SECURITY.md).

```bash
uv sync
uv run pytest
```

Tests use synthetic data only.

## License

[Apache-2.0](LICENSE). The spaCy model `fr_core_news_md` is not part of this package and keeps its own license (LGPL-LR).
