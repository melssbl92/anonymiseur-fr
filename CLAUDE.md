# CLAUDE.md

Guidance for anyone (human or AI assistant) working in this repository. Contribution process: [CONTRIBUTING.md](CONTRIBUTING.md). Benchmark method: [docs/benchmark.md](docs/benchmark.md).

## What this project is

anonymiseur-fr pseudonymises French personal data in text before it is sent to an LLM, then restores the real values in the answer. It targets French financial documents (tax notices, KYC, bank statements, engagement letters, payslips). It plugs into existing tools (Presidio, LLM Guard, PrivAiTe, LiteLLM) rather than replacing them.

## Commands

```bash
uv sync                                       # dev install, includes the spaCy model fr_core_news_md
uv run pytest                                 # tests + coverage (tests/ and bench/tests/)
uv run ruff check && uv run ruff format --check
uv run mypy                                   # src/ and bench/src/
uv run bench --outils anonymiseur-fr,motifs   # benchmark, light tools only
uv run bench                                  # every tool (downloads several GB the first time)
uv run anonymiseur-fr telecharger-modele      # install the spaCy model outside the dev setup
```

The CI runs ruff, mypy and pytest on Python 3.11 to 3.14 (the range presidio-analyzer supports).

## Layout

- `src/anonymiseur_fr/`: the published package. `core.py` (recognizers, `Anonymiseur.detecter / masquer / retablir`), `cli.py`, `api.py` (stateless FastAPI).
- `bench/`: uv workspace member, never published. `generateur.py` + `gabarits.py` + `bruit.py` build the corpus, `metriques.py` scores, `rapport.py` writes the tables, `bench/outils/` holds one adapter per compared tool (each runs in its own isolated, pinned environment), `bench/corpus/corpus.jsonl` is the versioned corpus, `bench/resultats/` the scores.

## Code rules

Write code like a senior engineer, not like an AI:

- **Explicit names.** A function or variable says what it holds or does; no `data`, `result2`, `tmp`. Identifiers are in French, matching the existing code.
- **Comments explain why, never what.** No comment that paraphrases the next line. One line, only where the code cannot show the reason (a spec quirk, a library behaviour, a trade-off).
- **No defensive code without a real case.** No `try/except`, `None` check or validation for a situation that cannot happen. Validate at trust boundaries (HTTP input, files, CLI) and nowhere else.
- **No premature abstraction.** No base class, factory, registry, option or config for a single use. Three similar lines beat a wrong abstraction.
- **No dead code, no feature nobody asked for.** Delete rather than comment out.
- **Smallest complete change.** Reuse what the repo already has before adding anything; touch every caller, test and fixture the change affects.
- **The existing code is the style reference.**

Process rules:

- Every feature or fix comes with its tests. **Synthetic data only**, **no network in tests**. Identifiers in tests have their check key computed, never copied from a real document.
- **Never invent a figure.** Every number in the README or the docs comes from a script in the repository that can be re-run (`uv run bench` writes the benchmark tables).
- Small, explicit commits: one per logical change.
- Do not break the public API (`Anonymiseur.masquer / retablir / detecter`, HTTP routes, CLI) without flagging it and offering a migration; record breaking changes in [CHANGELOG.md](CHANGELOG.md).
- New dependency or model: check that its license is compatible with Apache-2.0 and state its size. Heavy models stay optional (extras), and the benchmark installs compared tools only in their isolated environments.
- Reuse no code, data or document template from a real company.
- The benchmark corpus is deterministic (seed 2026, Faker pinned): a change to the generator changes `corpus.jsonl`, which must be regenerated and committed with it.

## Recognizers (Presidio conventions)

Recognizers for French identifiers are written so that contributing them to [Presidio](https://github.com/data-privacy-stack/presidio) is a matter of moving files. Write "Presidio", never "Microsoft Presidio". Before writing one, read in the Presidio repository: `AGENTS.md`, `CONTRIBUTING.md`, `.github/instructions/recognizers.instructions.md`, and a German recognizer (`DE_TAX_ID`) as a model.

- One `PatternRecognizer` class per identifier, with `COUNTRY_CODE = "fr"` and `supported_language = "fr"`.
- A constructor compatible with Presidio's YAML loader: it accepts and passes on `name`, `supported_entity`, `context`, and the other base-class arguments.
- A docstring that cites the official source of the format and describes the validation algorithm. Never invent a check key when no official one exists.
- A base score calibrated on the pattern alone, following Presidio's scale, with the strength label in the pattern name. The check key is verified in `validate_result`.
- Long, unambiguous context words: Presidio matches them as substrings, so `nir` would fire on *avenir* or *fournir*.
- Regexes without catastrophic backtracking risk (ReDoS): bounded repetitions, no nested quantifiers.
- Tests at Presidio's level: exact scores (no ranges), exact entity boundaries, value inside a sentence, same-shape number with a wrong key not detected, effect of context words on the score.
- Recognizers must remain contributable under the MIT license: write them entirely from the official specification. Copyleft libraries (python-stdnum, LGPL) may only be used to cross-check an algorithm, never copied; the cited source is always the official specification.

## Legal vocabulary

This tool performs **pseudonymisation** in the sense of GDPR Article 4(5), not anonymisation: whoever holds the mapping table can restore the data, and the masked text is still personal data. Use "anonymisation" only for generalisation features explicitly described as such (for example amounts into ranges, date of birth into age bands), and say when a feature actually reduces re-identification risk.
