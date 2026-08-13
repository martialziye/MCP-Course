"""Tests for the official French tax-policy RSS MCP server."""

import asyncio
import unittest
from types import SimpleNamespace
from unittest.mock import patch

import MainCode.Scenario3.feed_mcp as tax_module


SAMPLE_ENTRIES = [
    {
        "title": "TVA - Taux réduits - Produits alimentaires",
        "summary": "Mise à jour du taux de TVA (identifiant juridique BOI-TVA; publié le 10/08/2026)",
        "link": "https://bofip.impots.gouv.fr/example-tva",
    },
    {
        "title": "IR - Réductions et crédits d'impôt - Dons",
        "summary": "Précisions sur le crédit d'impôt (identifiant juridique BOI-IR; publié le 09/08/2026)",
        "link": "https://bofip.impots.gouv.fr/example-ir",
    },
    {
        "title": "IS - Liquidation et taux",
        "summary": "Mise à jour de l'impôt sur les sociétés (publié le 08/08/2026)",
        "link": "https://bofip.impots.gouv.fr/example-is",
    },
]


def sample_feed() -> SimpleNamespace:
    return SimpleNamespace(status=200, bozo=False, entries=SAMPLE_ENTRIES)


class FrenchTaxPolicyTests(unittest.TestCase):
    @patch.object(tax_module.feedparser, "parse", return_value=sample_feed())
    def test_latest_policies_can_filter_category(self, parse_mock) -> None:
        result = tax_module.fr_tax_latest_policies(category="tva")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["items"][0]["category"], "TVA")
        self.assertEqual(result["items"][0]["published_date"], "10/08/2026")
        parse_mock.assert_called_once_with(tax_module.BOFIP_RSS_URL)

    @patch.object(tax_module.feedparser, "parse", return_value=sample_feed())
    def test_search_is_accent_insensitive(self, _parse_mock) -> None:
        result = tax_module.fr_tax_search_policies("credit")
        self.assertEqual(result["count"], 1)
        self.assertEqual(result["items"][0]["category"], "IR")

    @patch.object(tax_module.feedparser, "parse", return_value=sample_feed())
    def test_empty_search_result_is_a_real_empty_list(self, _parse_mock) -> None:
        result = tax_module.fr_tax_search_policies("cryptocurrency")
        self.assertEqual(result["items"], [])
        self.assertEqual(result["count"], 0)

    def test_input_validation(self) -> None:
        with self.assertRaisesRegex(ValueError, "cannot be blank"):
            tax_module.fr_tax_search_policies("   ")
        with self.assertRaisesRegex(ValueError, "between 1 and 20"):
            tax_module.fr_tax_latest_policies(max_results=0)

    @patch.object(
        tax_module.feedparser,
        "parse",
        return_value=SimpleNamespace(status=503, bozo=True, entries=[]),
    )
    def test_feed_failure_is_actionable(self, _parse_mock) -> None:
        with self.assertRaisesRegex(RuntimeError, "HTTP status 503"):
            tax_module.fr_tax_latest_policies()

    def test_source_info_identifies_official_publisher(self) -> None:
        result = tax_module.fr_tax_source_info()
        self.assertIn("Direction générale des Finances publiques", result["publisher"])
        self.assertEqual(result["common_categories"]["TVA"], "Taxe sur la valeur ajoutée")

    def test_server_registers_three_tools(self) -> None:
        tools = asyncio.run(tax_module.mcp.list_tools())
        self.assertEqual(
            {tool.name for tool in tools},
            {"fr_tax_latest_policies", "fr_tax_search_policies", "fr_tax_source_info"},
        )


if __name__ == "__main__":
    unittest.main()
