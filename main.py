"""Apify Store Actor entrypoint for openFDA Compliance & Recall Intelligence (PPE)."""
from __future__ import annotations

import asyncio

from apify import Actor

from fda_client import query_openfda


async def _safe_charge(event_name: str, count: int = 1) -> None:
    if count <= 0:
        return
    try:
        await Actor.charge(event_name=event_name, count=count)
    except Exception as exc:  # pragma: no cover - local env compatibility
        Actor.log.debug(f"Skipping charge({event_name}, {count}): {exc}")


async def main() -> None:
    async with Actor:
        inp = await Actor.get_input() or {}
        dataset = str(inp.get("dataset", "drug_recalls")).strip()
        query = str(inp.get("query", "")).strip()
        limit = max(1, min(100, int(inp.get("limit", 25))))
        include_markdown = bool(inp.get("includeMarkdownSummary", True))

        await _safe_charge("actor-start", 1)
        Actor.log.info(f"Querying openFDA dataset={dataset}, query={query!r}, limit={limit}")
        records = query_openfda(dataset, query, limit, include_markdown)

        if records:
            await Actor.push_data(records)
            await _safe_charge("fda-record", len(records))
        Actor.log.info(f"Pushed {len(records)} openFDA record(s).")


if __name__ == "__main__":
    asyncio.run(main())
