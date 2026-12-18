"""Validate evidence report structure, consistency and content identifier, not authenticity."""
import argparse
import hashlib
import json
from pathlib import Path
from jsonschema import Draft202012Validator

SCHEMA = json.loads((Path(__file__).parent / "schema" / "report.schema.json").read_text())
CHAINS = {"robinhood": 4663, "ethereum": 1, "base": 8453, "hyperevm": 999}

def calculate_digest(report, *, ascii_escape=True):
    payload = {k: v for k, v in report.items() if k != "report_sha256"}
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=ascii_escape).encode("utf-8")).hexdigest()

def validate(report):
    Draft202012Validator(SCHEMA).validate(report)
    if report["chain_id"] != CHAINS[report["chain"]]:
        raise ValueError("chain ID mismatch")
    observed = [o["evidence"] for o in report["observations"] if o["state"] == "observed"]
    states = {o["state"] for o in report["observations"]}
    names = [o["provider"] for o in report["observations"]]
    if len(names) != len(set(names)):
        raise ValueError("duplicate provider label")
    for e in observed:
        if e["transaction_hash"] != report["transaction_hash"] or e["chain_id"] != report["chain_id"]:
            raise ValueError("observation identity mismatch")
    if not observed:
        verdict = "pending_observed" if "pending" in states else "not_observed" if states == {"not_observed"} else "insufficient_evidence"
    elif any(e != observed[0] for e in observed) or "pending" in states:
        verdict = "provider_disagreement"
    else:
        verdict = "provider_agreement" if len(observed) >= 2 else "single_provider_only"
    agreed = observed[0] if verdict in {"provider_agreement", "single_provider_only"} else None
    summary = {
        "verdict": verdict, "observed_receipts": len(observed),
        "total_providers": len(report["observations"]),
        "receipt_status": agreed["status"] if agreed else None,
        "transaction_value_wei": agreed["transaction_value_wei"] if agreed else None,
        "block_number": agreed["block_number"] if agreed else None,
        "finality": "not_evaluated",
    }
    if report["verdict"] != verdict or report["summary"] != summary:
        raise ValueError("summary/verdict does not match observations")
    expected = (
        f"Receipt status: {summary['receipt_status'] or 'undetermined'} | "
        f"Native transaction value: {summary['transaction_value_wei'] if agreed else 'undetermined'} wei | "
        f"Provider verdict: {verdict} | Receipts observed: {len(observed)}/{len(names)} | Finality: not evaluated."
    )
    if report["display_report"] != expected:
        raise ValueError("display report mismatch")
    if report["report_sha256"] not in {calculate_digest(report), calculate_digest(report, ascii_escape=False)}:
        raise ValueError("report digest mismatch")
    return True

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    args = parser.parse_args()
    try:
        validate(json.loads(args.report.read_text()))
    except Exception as exc:
        parser.exit(1, f"INVALID: {exc}\n")
    print("VALID STRUCTURE AND CONTENT DIGEST — not proof of authenticity")

if __name__ == "__main__":
    main()
