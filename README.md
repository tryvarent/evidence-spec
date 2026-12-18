# Evidence Spec

Versioned report contract for [Veritas v0.9.1](https://github.com/tryvarent/veritas) and the Robinhood [TypeScript SDK](https://github.com/tryvarent/veritas-sdk). A practical interoperability profile, not a chain consensus protocol.

- `schema/report.schema.json`: Draft 2020-12 JSON Schema.
- `validate_report.py`: schema, observation identity, verdict and summary consistency, display string and digest validation.
- `fixtures/robinhood-agreement.json`: actual historical transaction report, not live network state.

## Validate

```sh
python -m pip install -r requirements.txt
python validate_report.py fixtures/robinhood-agreement.json
python -m unittest discover -s tests -v
```

## Verdict semantics

| Verdict | Meaning |
|---|---|
| provider_agreement | At least two equal observed receipts, no conflicting or pending observation. |
| single_provider_only | Exactly one observed receipt, no conflicting pending result. |
| provider_disagreement | Conflicting observed evidence or an observed receipt together with pending evidence. |
| pending_observed | No receipt, at least one pending observation. |
| not_observed | All observations are not observed. |
| insufficient_evidence | No supported conclusion from available observations. |

Native amounts are non-negative integer decimal strings; block and gas quantities are JSON integers. Receipt success is not finality or delivery proof. Finality remains not evaluated. Only agreement or single-provider reports may carry selected status, value and block fields.

The content identifier is SHA-256 of compact sorted-key JSON excluding the identifier itself. The Python implementation uses ASCII escaping; the browser implementation uses UTF-8 JSON strings. This validator accepts either representation for v0.9.1 (they match for ASCII-only reports). The report digest detects content changes, not whether data is true or signed. A consumer must independently decide whether to trust the RPC providers.

The schema validates normalized lowercase addresses and hashes; malformed historical reports outside these constraints are rejected. No wallet, API access or network calls are required for validation.
