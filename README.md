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

## Benchmark

Measured on a public, reproducible corpus of 700 synthetic French financial documents (tax notices, KYC forms, engagement letters, bank statements, payslips, client emails, meeting notes), half of them with OCR-like noise. **Entities fully masked** is the share of personal data whose every letter and digit is hidden from the LLM. **Decoys** are case or transaction numbers shaped like a NIR, tax number, SIREN or card number but with a wrong check key: masking them is a false positive. Brackets: 95% bootstrap confidence intervals. Each tool runs in its default configuration, in its own pinned environment.

<!-- bench:debut -->
| Tool | Version | Entities fully masked | Severity-weighted | Decoys masked ↓ | Char. precision | s / 1,000 words |
| --- | --- | --- | --- | --- | --- | --- |
| PrivAiTe | 0.8.5 | **80.9% [79.4–82.4]** | 80.3% [78.8–81.9] | 93.3% [91.0–95.5] | 69.1% [68.0–70.0] | 1.255 |
| Presidio | 2.2.366 | **52.9% [51.6–54.2]** | 52.7% [51.3–54.0] | 6.5% [4.5–8.8] | 53.6% [52.3–54.9] | 0.114 |
| Motifs seuls | 0.1.0 | **52.8% [51.9–53.7]** | 48.9% [47.9–49.9] | 97.6% [96.1–98.8] | 73.7% [72.3–74.9] | 0.001 |
| LLM Guard | 0.3.16 | **46.2% [45.0–47.4]** | 49.1% [47.8–50.4] | 33.5% [29.6–37.8] | 86.9% [85.8–87.9] | 0.818 |
| anonymiseur-fr | 0.1.0 | **35.1% [34.1–36.1]** | 40.1% [38.9–41.3] | 0.0% [0.0–0.0] | 74.5% [73.5–75.3] | 0.082 |
| piimask | 0.2.0 | **34.6% [33.7–35.5]** | 32.0% [31.1–32.9] | 78.5% [74.8–82.0] | 87.4% [86.5–88.3] | 0.001 |
| GDPR Pseudonymizer | 2.3.2 | **31.5% [30.4–32.6]** | 34.4% [33.2–35.7] | 0.2% [0.0–0.6] | 52.6% [51.1–54.0] | 0.088 |
| veil-pii | 0.5.0 | **15.7% [14.9–16.4]** | 15.3% [14.6–16.1] | 0.0% [0.0–0.0] | 100.0% [100.0–100.0] | 0.003 |
<!-- bench:fin -->

This is the baseline before French identifiers are added: anonymiseur-fr 0.1.0 only detects names, IBAN, NIR and addresses. Per-type, per-document and clean/noisy tables: [bench/resultats/RESULTATS.md](bench/resultats/RESULTATS.md). Method, tool configurations, severity scale and limits: [docs/benchmark.md](docs/benchmark.md). Dataset card: [bench/corpus/README.md](bench/corpus/README.md). Regenerate everything with `uv run bench`.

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
uv run bench --outils anonymiseur-fr,motifs   # benchmark, light tools only
```

Tests use synthetic data only.

## License

[Apache-2.0](LICENSE). The spaCy model `fr_core_news_md` is not part of this package and keeps its own license (LGPL-LR).
