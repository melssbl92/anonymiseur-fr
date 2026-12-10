# Contributing

Thanks for helping. Issues and pull requests are welcome in English or French.

## Setup

Requires Python 3.11 to 3.14 and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
```

The development group installs the French spaCy model `fr_core_news_md`, so tests run right away.

## Checks

The CI runs the same commands on Python 3.11 to 3.14:

```bash
uv run ruff check
uv run ruff format --check
uv run mypy
uv run pytest
```

## Rules

- **Synthetic data only**, in tests, examples, issues and benchmarks. Build identifiers with a valid check key by computing it, never by copying a real one.
- **No network in tests.**
- Every feature or fix comes with its tests.
- One logical change per commit.
- Do not reuse code, data or document templates from a real company.
- Legal wording: this tool performs **pseudonymisation** (GDPR Art. 4(5)), not anonymisation. Use "anonymisation" only for generalisation features that are explicitly described as such.
- New dependency or model: state its license (must be compatible with Apache-2.0) and its size in the pull request. Heavy models go into optional extras.

## Recognizers

Recognizers for French identifiers are written to be contributed upstream to [Presidio](https://github.com/data-privacy-stack/presidio), which is MIT-licensed. They follow Presidio's conventions (one `PatternRecognizer` per identifier, docstring citing the official specification, check key verified in `validate_result`, ReDoS-safe patterns).

By contributing to a recognizer, you agree that your contribution may also be distributed under the MIT license. Write recognizers from the official specification: do not copy code from other projects, especially copyleft ones (such as python-stdnum, LGPL), which may only be used to cross-check an algorithm.

## Reporting a leak

See [SECURITY.md](SECURITY.md). Never put real personal data in a public issue.
