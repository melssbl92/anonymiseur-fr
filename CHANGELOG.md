# Changelog

All notable changes to this project are documented here. Format: [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), versions follow [Semantic Versioning](https://semver.org/).

## [Unreleased]

### Added

- Apache-2.0 license, `CONTRIBUTING.md`, `SECURITY.md`, English README (French version in `README.fr.md`).
- `anonymiseur-fr telecharger-modele` command to install the French spaCy model.
- `py.typed` marker.
- CI: ruff, mypy and pytest with coverage on Python 3.11 to 3.14.
- `Anonymiseur.detecter(texte)`: positions and types of the personal data `masquer` replaces.
- French financial PII benchmark (`uv run bench`): a synthetic, annotated corpus of 700 financial documents with noise and wrong-key decoys (CC-BY-4.0, ready for Hugging Face), entity-level metrics with bootstrap confidence intervals, severity weighting, and a comparison with Presidio, LLM Guard, PrivAiTe, GDPR Pseudonymizer, veil-pii, piimask and a pattern baseline. Method: `docs/benchmark.md`.

### Changed

- **Breaking**: Python 3.11 to 3.14 is required, as for presidio-analyzer.
- **Breaking**: the spaCy model `fr_core_news_md` is no longer a package dependency (PyPI refuses direct URLs). Install it with `anonymiseur-fr telecharger-modele`. If it is missing, `Anonymiseur()` raises `ModeleAbsentError` instead of letting Presidio download it silently.

### Fixed

- CLI: the mapping table is now readable by its owner only (`600`) even when the file already existed with wider permissions.

## [0.1.0]

### Added

- Reversible masking of names, IBAN, NIR and postal addresses with Presidio and spaCy.
- Command line interface and stateless HTTP API.
