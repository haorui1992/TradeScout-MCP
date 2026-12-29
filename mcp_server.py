#!/usr/bin/env python3
"""MCP Server layer: let Claude / Gemini / Cursor / any MCP client call TradeScout.

Run with:
    python mcp_server.py
"""
from __future__ import annotations

from fastmcp import FastMCP

from scout import DEFAULT_MODEL, research_lead

mcp = FastMCP("TradeScout-B2B-Research")


@mcp.tool()
def analyze_b2b_buyer(
    company_name: str,
    website: str,
    country: str,
    industry_focus: str = "plastic recycling machinery",
) -> dict:
    """Research a B2B overseas buyer from their public website (with search fallback),
    score their fit 1-10, extract verified public contact info, and draft a compliant
    cold outreach email. Returns structured error info instead of crashing.
    """
    try:
        return research_lead(company_name, website, country, industry_focus)
    except Exception as exc:  # noqa: BLE001 - MCP tools should return structured errors
        return {
            "company_name": company_name,
            "website": website,
            "country": country,
            "error": str(exc),
        }


@mcp.tool()
def analyze_b2b_buyer_from_text(
    company_name: str,
    country: str,
    public_text: str,
    industry_focus: str = "plastic recycling machinery",
) -> dict:
    """Research a B2B buyer from public text you already collected (e.g. from a
    scraper, CRM or search result). No website fetching is performed.
    """
    try:
        return research_lead(
            company_name,
            website="",
            country=country,
            industry_focus=industry_focus,
            raw_text=public_text,
        )
    except Exception as exc:  # noqa: BLE001
        return {"company_name": company_name, "country": country, "error": str(exc)}


if __name__ == "__main__":
    mcp.run()
