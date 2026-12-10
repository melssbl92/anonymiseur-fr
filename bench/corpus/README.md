---
license: cc-by-4.0
language:
  - fr
pretty_name: French financial documents with synthetic personal data
size_categories:
  - n<1K
task_categories:
  - token-classification
tags:
  - pii
  - pseudonymization
  - gdpr
  - finance
  - synthetic
configs:
  - config_name: default
    data_files:
      - split: test
        path: corpus.jsonl
---

# French financial documents with synthetic personal data

700 synthetic French financial documents with every personal data entity annotated by character offsets, plus decoys: numbers shaped like identifiers but with a wrong check key. Built to evaluate tools that pseudonymise text before it is sent to an LLM.

All data is fake. No real person, company or document was used: names and addresses come from [Faker](https://github.com/joke2k/faker) `fr_FR`, identifiers from generators that compute valid check keys, and the document templates were written for this dataset.

## Content

7 document types × 100: tax notices, KYC forms, accounting engagement letters, bank statements, payslips, client emails, wealth-management meeting notes. Half the documents carry realistic noise (lowercase, typos, line breaks, OCR confusions, flattened tables).

15 entity types: `PERSONNE`, `ADRESSE`, `EMAIL`, `TELEPHONE`, `DATE_NAISSANCE`, `NIR` (French social security number), `NUMERO_FISCAL` (tax number), `CARTE_IDENTITE`, `PASSEPORT`, `IBAN`, `RIB`, `BIC`, `CARTE_BANCAIRE`, `SIREN`, `SIRET`. Each appears at least 200 times. Exact counts per type: [RESULTATS.md](../resultats/RESULTATS.md).

## Format

One JSON document per line:

```json
{
  "id": "releve_bancaire-042",
  "type_document": "releve_bancaire",
  "bruits": ["ocr", "tableau_aplati"],
  "texte": "...",
  "entites": [{"debut": 120, "fin": 147, "type": "IBAN", "valeur": "FR76 ..."}],
  "leurres": [{"debut": 300, "fin": 319, "type": "CARTE_BANCAIRE", "valeur": "..."}]
}
```

Offsets are Python string indices: `texte[debut:fin] == valeur`. `leurres` are not personal data: a tool that masks them produces a false positive. `bruits` lists the noise applied to the document (empty: clean).

There is a single `test` split. The dataset is meant for evaluation: training on it would invalidate comparisons made with it.

## Generation

```bash
uv run bench --outils motifs   # regenerates corpus.jsonl, identical byte for byte
```

Seed 2026, Faker 40.69.0. Method, annotation conventions, check-key sources and limits: [docs/benchmark.md](../../docs/benchmark.md).

## Limits

Synthetic documents are more regular than real ones; the templates come from a single author. Identity card, passport and BIC numbers follow public format descriptions, without a check key. See [docs/benchmark.md](../../docs/benchmark.md#limits).

## License

The data is licensed [CC-BY-4.0](https://creativecommons.org/licenses/by/4.0/). The generator code is licensed Apache-2.0, as the rest of the [anonymiseur-fr](https://github.com/melssbl92/anonymiseur-fr) repository.
