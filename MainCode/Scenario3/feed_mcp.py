"""MCP tools for searching official French tax-policy publications."""

from __future__ import annotations

import re
import unicodedata
from typing import Annotated, Any

import feedparser
from fastmcp import FastMCP
from pydantic import Field


mcp = FastMCP(name="french_tax_policy_mcp")

BOFIP_RSS_URL = "https://bofip.impots.gouv.fr/bofip/ext/rss/last-rss.xml"
BOFIP_SOURCE_URL = "https://bofip.impots.gouv.fr/"
BOFIP_RSS_INFO_URL = "https://bofip.impots.gouv.fr/flux-rss"
MaxResults = Annotated[int, Field(ge=1, le=20, description="Maximum policies to return")]

READ_ONLY_ANNOTATIONS = {
    "readOnlyHint": True,
    "destructiveHint": False,
    "idempotentHint": True,
    "openWorldHint": True,
}


def _normalize(value: str) -> str:
    """Normalize accents and case for forgiving French-language search."""
    decomposed = unicodedata.normalize("NFKD", value)
    return "".join(character for character in decomposed if not unicodedata.combining(character)).casefold()


def _validate_max_results(max_results: int) -> None:
    if not 1 <= max_results <= 20:
        raise ValueError("max_results must be between 1 and 20")


def _load_entries() -> list[Any]:
    feed = feedparser.parse(BOFIP_RSS_URL)
    entries = list(getattr(feed, "entries", []))
    status = getattr(feed, "status", 200)
    if status and status >= 400:
        raise RuntimeError(f"BOFiP RSS request failed with HTTP status {status}")
    if getattr(feed, "bozo", False) and not entries:
        raise RuntimeError("BOFiP RSS returned an invalid or unreadable feed")
    return entries


def _format_entry(entry: Any) -> dict[str, str]:
    title = entry.get("title", "").strip()
    summary = entry.get("summary", "").strip()
    date_match = re.search(r"publi[ée] le (\d{2}/\d{2}/\d{4})", summary, flags=re.IGNORECASE)
    return {
        "title": title,
        "category": title.split(" - ", 1)[0].strip() if " - " in title else "Other",
        "summary": summary,
        "published_date": date_match.group(1) if date_match else "",
        "url": entry.get("link", ""),
        "source": "BOFiP-Impôts (Direction générale des Finances publiques)",
    }


def fr_tax_latest_policies(
    max_results: MaxResults = 5,
    category: str | None = None,
) -> dict[str, Any]:
    """Return the latest official French tax publications, optionally by category code."""
    _validate_max_results(max_results)
    normalized_category = _normalize(category.strip()) if category else None
    policies = []
    for entry in _load_entries():
        policy = _format_entry(entry)
        if normalized_category and _normalize(policy["category"]) != normalized_category:
            continue
        policies.append(policy)
        if len(policies) >= max_results:
            break
    return {
        "items": policies,
        "count": len(policies),
        "source_url": BOFIP_SOURCE_URL,
    }


def fr_tax_search_policies(
    query: str,
    max_results: MaxResults = 5,
    category: str | None = None,
) -> dict[str, Any]:
    """Search official French tax titles and summaries from the current BOFiP RSS feed."""
    _validate_max_results(max_results)
    normalized_query = _normalize(query.strip())
    if not normalized_query:
        raise ValueError("query cannot be blank")
    normalized_category = _normalize(category.strip()) if category else None

    matches = []
    for entry in _load_entries():
        policy = _format_entry(entry)
        if normalized_category and _normalize(policy["category"]) != normalized_category:
            continue
        searchable = _normalize(f"{policy['title']} {policy['summary']}")
        if normalized_query in searchable:
            matches.append(policy)
        if len(matches) >= max_results:
            break
    return {
        "items": matches,
        "count": len(matches),
        "query": query.strip(),
        "source_url": BOFIP_SOURCE_URL,
    }


def fr_tax_source_info() -> dict[str, Any]:
    """Explain the official source, common BOFiP category codes, and usage limits."""
    return {
        "name": "Bulletin Officiel des Finances Publiques - Impôts (BOFiP-Impôts)",
        "publisher": "Direction générale des Finances publiques, République française",
        "website": BOFIP_SOURCE_URL,
        "rss_feed": BOFIP_RSS_URL,
        "rss_information": BOFIP_RSS_INFO_URL,
        "common_categories": {
            "IR": "Impôt sur le revenu",
            "RSA": "Revenus salariaux et assimilés",
            "TVA": "Taxe sur la valeur ajoutée",
            "IS": "Impôt sur les sociétés",
            "BIC": "Bénéfices industriels et commerciaux",
            "RFPI": "Revenus fonciers et patrimoine immobilier",
            "INT": "Fiscalité internationale",
        },
        "disclaimer": (
            "This tutorial searches recent official publications but does not provide tax or legal advice. "
            "Open the linked BOFiP document and consult a qualified professional for a real case."
        ),
    }


mcp.tool(
    name="fr_tax_latest_policies",
    title="Latest French Tax Policies",
    annotations=READ_ONLY_ANNOTATIONS,
)(fr_tax_latest_policies)
mcp.tool(
    name="fr_tax_search_policies",
    title="Search French Tax Policies",
    annotations=READ_ONLY_ANNOTATIONS,
)(fr_tax_search_policies)
mcp.tool(
    name="fr_tax_source_info",
    title="French Tax Policy Source Information",
    annotations=READ_ONLY_ANNOTATIONS,
)(fr_tax_source_info)


if __name__ == "__main__":
    mcp.run()
