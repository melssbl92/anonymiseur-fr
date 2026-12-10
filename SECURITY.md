# Security policy

anonymiseur-fr exists to keep personal data out of LLM prompts. Anything that lets real personal data reach the LLM, or exposes the mapping table, is a security issue.

## What to report

- **Leak**: personal data in a format the README lists as supported, left in clear in the masked text (for example a NIR or IBAN with a valid check key).
- **Wrong restoration**: `retablir` puts a value where it does not belong, or a token survives that should have been restored.
- **Table exposure**: the mapping table written with loose permissions, logged, cached or kept by the HTTP API.
- Any vulnerability in the code or the HTTP API.

A data type the README lists as not covered is a feature request: open a regular issue.

## How to report

Report privately through GitHub: **Security** tab → **Report a vulnerability**. Do not open a public issue for a leak.

Include the smallest input that reproduces the problem, the command or code you ran, and the output.

**Use synthetic data only.** Never send a real name, NIR, IBAN or document, even partially redacted. If the problem only shows up on a real document, rebuild a fake one with the same layout and generated values.

## Supported versions

Only the latest release receives fixes.
