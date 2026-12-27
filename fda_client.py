"""Pure-stdlib openFDA compliance client optimized for AI agents & MCP."""
from __future__ import annotations

import argparse
import json
import urllib.error
import urllib.parse
import urllib.request
from typing import Any

ENDPOINTS = {
    "drug_recalls": "https://api.fda.gov/drug/enforcement.json",
    "device_recalls": "https://api.fda.gov/device/enforcement.json",
    "food_recalls": "https://api.fda.gov/food/enforcement.json",
    "device_510k": "https://api.fda.gov/device/510k.json",
    "drug_events": "https://api.fda.gov/drug/event.json",
}

USER_AGENT = "OpenFDAComplianceMCP/1.0 (+https://apify.com/dmkwon)"


def _normalize_record(dataset: str, row: dict[str, Any], include_md: bool) -> dict[str, Any]:
    if dataset in ("drug_recalls", "device_recalls", "food_recalls"):
        rec = {
            "dataset": dataset,
            "recall_number": row.get("recall_number", ""),
            "classification": row.get("classification", ""),
            "status": row.get("status", ""),
            "recalling_firm": row.get("recalling_firm", ""),
            "product_description": (row.get("product_description") or "")[:400],
            "reason_for_recall": (row.get("reason_for_recall") or "")[:400],
            "state": row.get("state", ""),
            "country": row.get("country", ""),
            "report_date": row.get("report_date", ""),
            "recall_initiation_date": row.get("recall_initiation_date", ""),
        }
        if include_md:
            rec["markdown_summary"] = (
                f"**{rec['classification']} Recall `{rec['recall_number']}`** — {rec['recalling_firm']} "
                f"({rec['status']}, {rec['report_date']}): {rec['reason_for_recall'][:200]}"
            )
        return rec

    if dataset == "device_510k":
        rec = {
            "dataset": dataset,
            "k_number": row.get("k_number", ""),
            "device_name": row.get("device_name", ""),
            "applicant": row.get("applicant", ""),
            "decision_code": row.get("decision_code", ""),
            "decision_description": row.get("decision_description", ""),
            "decision_date": row.get("decision_date", ""),
            "product_code": row.get("product_code", ""),
            "advisory_committee_description": row.get("advisory_committee_description", ""),
            "statement_or_summary": row.get("statement_or_summary", ""),
        }
        if include_md:
            rec["markdown_summary"] = (
                f"**510(k) `{rec['k_number']}`** — {rec['device_name']} by {rec['applicant']} "
                f"({rec['decision_description']}, {rec['decision_date']})"
            )
        return rec

    # drug_events (FAERS)
    patient = row.get("patient") or {}
    drugs = [d.get("medicinalproduct", "") for d in (patient.get("drug") or []) if d.get("medicinalproduct")]
    reactions = [r.get("reactionmeddrapt", "") for r in (patient.get("reaction") or []) if r.get("reactionmeddrapt")]
    rec = {
        "dataset": dataset,
        "safetyreportid": row.get("safetyreportid", ""),
        "receivedate": row.get("receivedate", ""),
        "serious": row.get("serious", ""),
        "occurcountry": row.get("occurcountry", ""),
        "drugs": drugs[:8],
        "reactions": reactions[:8],
    }
    if include_md:
        rec["markdown_summary"] = (
            f"**FAERS Report `{rec['safetyreportid']}`** ({rec['receivedate']}, serious={rec['serious']}) — "
            f"Drugs: {', '.join(drugs[:4]) or 'N/A'} | Reactions: {', '.join(reactions[:4]) or 'N/A'}"
        )
    return rec


def query_openfda(
    dataset: str = "drug_recalls",
    query: str = "",
    limit: int = 25,
    include_markdown: bool = True,
) -> list[dict[str, Any]]:
    if dataset not in ENDPOINTS:
        raise ValueError(f"Unsupported dataset: {dataset}")
    params: dict[str, str] = {"limit": str(max(1, min(100, limit)))}
    q = (query or "").strip()
    if q:
        params["search"] = f'"{q}"' if (":" not in q and " " in q) else q
    url = f"{ENDPOINTS[dataset]}?{urllib.parse.urlencode(params)}"
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            payload = json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return []
        raise
    rows = payload.get("results") or []
    return [_normalize_record(dataset, r, include_markdown) for r in rows]


def _cli() -> int:
    ap = argparse.ArgumentParser(description="Live test CLI for openFDA Compliance MCP.")
    ap.add_argument("--dataset", default="drug_recalls", choices=list(ENDPOINTS.keys()))
    ap.add_argument("--query", default="")
    ap.add_argument("--limit", type=int, default=3)
    args = ap.parse_args()
    out = query_openfda(args.dataset, args.query, args.limit, True)
    print(json.dumps({"dataset": args.dataset, "count": len(out), "results": out}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(_cli())
