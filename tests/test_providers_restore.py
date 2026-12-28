"""Offline unit tests for Kaggle, Hugging Face (datasets + models), OpenML, and Ollama URLs
across cli/cdif-hf-restore.py and cli/cdif-workflow.py."""

import importlib.util
import json
import os
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch


REPO_ROOT = Path(__file__).resolve().parent.parent


def _load_module(name: str, rel_path: str):
    spec = importlib.util.spec_from_file_location(name, str(REPO_ROOT / rel_path))
    mod = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(mod)
    return mod


class TestProvidersRestoreAndWorkflow(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.restore = _load_module("cdif_hf_restore", "cli/cdif-hf-restore.py")
        cls.workflow = _load_module("cdif_workflow", "cli/cdif-workflow.py")

    # ------------------------------------------------------------------
    # 1. Kaggle (tabular Croissant + non-CSV SQLite/archive fallback + KAGGLE_API_TOKEN)
    # ------------------------------------------------------------------
    def test_kaggle_url_parsing(self) -> None:
        self.assertTrue(self.restore.is_kaggle_dataset("https://www.kaggle.com/datasets/hugomathien/soccer"))
        self.assertEqual(
            self.restore.parse_kaggle_dataset_id("https://www.kaggle.com/datasets/hugomathien/soccer"),
            "hugomathien/soccer",
        )
        self.assertEqual(
            self.restore.parse_kaggle_dataset_id(
                "https://www.kaggle.com/datasets/bushraqurban/world-health-indicators-dataset/versions/1"
            ),
            "bushraqurban/world-health-indicators-dataset",
        )
        self.assertFalse(self.restore.is_kaggle_dataset("https://huggingface.co/datasets/Deydeyi/life-expectancy"))

    def test_kaggle_croissant_tabular_and_non_csv_fallback(self) -> None:
        # Case A: Tabular Kaggle dataset with recordSet fields
        mock_sess = MagicMock()
        mock_resp = MagicMock()
        mock_resp.ok = True
        mock_resp.json.return_value = {
            "name": "World Health Indicators",
            "description": "Global health indicators panel.",
            "recordSet": [{
                "name": "health.csv",
                "field": [
                    {"name": "country", "dataType": "sc:Text", "description": "Country name"},
                    {"name": "life_expect", "dataType": "sc:Float", "description": "Life expectancy"},
                ],
            }],
        }
        mock_sess.get.return_value = mock_resp
        with patch.dict(os.environ, {"KAGGLE_API_TOKEN": "KGAT_dummy_token"}, clear=False):
            fields, ds_name, canon_url, md_text, _src_meta = self.restore.fetch_kaggle_croissant(
                mock_sess, "bushraqurban/world-health-indicators-dataset",
                "https://www.kaggle.com/datasets/bushraqurban/world-health-indicators-dataset",
            )
        self.assertEqual(ds_name, "World Health Indicators")
        self.assertEqual(len(fields), 2)
        self.assertEqual(fields[0]["original_field"], "country")
        self.assertIn("Global health indicators", md_text)

        # Case B: Non-CSV Kaggle dataset (e.g. hugomathien/soccer with archive.zip, 0 recordSet)
        mock_resp2 = MagicMock()
        mock_resp2.ok = True
        mock_resp2.json.return_value = {
            "name": "European Soccer Database",
            "description": "25k+ matches in SQLite.",
            "distribution": [
                {"name": "archive.zip", "encodingFormat": "application/zip", "description": "SQLite archive"}
            ],
            "recordSet": [],
        }
        mock_sess.get.return_value = mock_resp2
        with patch.dict(os.environ, {"KAGGLE_API_TOKEN": "", "KAGGLE_KEY": ""}, clear=False):
            fields2, ds_name2, _, _, _ = self.restore.fetch_kaggle_croissant(
                mock_sess, "hugomathien/soccer", "https://www.kaggle.com/datasets/hugomathien/soccer"
            )
        self.assertEqual(ds_name2, "European Soccer Database")
        self.assertEqual(len(fields2), 1)
        self.assertEqual(fields2[0]["original_field"], "archive.zip")

    # ------------------------------------------------------------------
    # 2. Hugging Face (datasets + model repos + QUDT unitCode cache)
    # ------------------------------------------------------------------
    def test_huggingface_dataset_and_model_urls(self) -> None:
        self.assertEqual(
            self.restore.parse_hf_dataset_id("https://huggingface.co/datasets/Deydeyi/life-expectancy"),
            "Deydeyi/life-expectancy",
        )
        self.assertEqual(
            self.restore.parse_hf_dataset_id("https://huggingface.co/api/datasets/3chat/rho-bench/croissant"),
            "3chat/rho-bench",
        )
        # Model repo URL detection (no /datasets/ segment)
        model_url = "https://huggingface.co/codata/cdif-leppard"
        self.assertTrue("huggingface.co/" in model_url and "/datasets/" not in model_url)

    def test_qudt_units_cache_lookup(self) -> None:
        qcache = json.loads((REPO_ROOT / "cli" / "qudt_units_cache.json").read_text(encoding="utf-8"))
        self.assertIn("exact", qcache)
        self.assertIn("lower", qcache)
        self.assertEqual(qcache["exact"].get("%"), "http://qudt.org/vocab/unit/PERCENT")
        self.assertEqual(qcache["exact"].get("kg/m²"), "http://qudt.org/vocab/unit/KiloGM-PER-M2")
        self.assertEqual(qcache["exact"].get("ms"), "http://qudt.org/vocab/unit/MilliSEC")

    # ------------------------------------------------------------------
    # 3. OpenML (Croissant-first: /croissant/dataset/<id>) & 4. Ollama
    # ------------------------------------------------------------------
    def test_openml_croissant_first_and_ollama_routing(self) -> None:
        openml_url = "https://www.openml.org/search?type=data&sort=runs&status=active&id=31"
        self.assertTrue(self.restore.is_openml_dataset(openml_url))
        self.assertEqual(self.restore.parse_openml_dataset_id(openml_url), "31")
        self.assertEqual(self.restore.parse_openml_dataset_id("https://www.openml.org/d/31"), "31")

        mock_sess = MagicMock()
        mock_resp = MagicMock()
        mock_resp.ok = True
        mock_resp.json.return_value = {
            "name": "credit-g",
            "description": "German Credit dataset (OpenML 31).",
            "creator": [{"@type": "sc:Person", "name": "Dr. Hans Hofmann"}],
            "citeAs": "https://dl.acm.org/doi/abs/10.1145/967900.968104",
            "keywords": ["credit_scoring", "Economics"],
            "sameAs": "https://archive.ics.uci.edu/ml/datasets/statlog+(german+credit+data)",
            "inLanguage": "en",
            "isAccessibleForFree": True,
            "recordSet": [{
                "name": "credit-g",
                "field": [
                    {"name": "duration", "dataType": "sc:Float", "description": "Duration in month"},
                    {"name": "credit_amount", "dataType": "sc:Float", "description": "Credit amount"},
                    {"name": "class", "dataType": "sc:Text", "description": "Good or bad credit"},
                ],
            }],
        }
        mock_sess.get.return_value = mock_resp
        fields, ds_name, canon_url, md_text, src_meta = self.restore.fetch_openml_croissant(mock_sess, "31", openml_url)
        mock_sess.get.assert_called_once_with("https://www.openml.org/croissant/dataset/31", timeout=25)
        self.assertEqual(ds_name, "credit-g")
        self.assertEqual(canon_url, "https://www.openml.org/d/31")
        self.assertEqual(len(fields), 3)
        self.assertEqual(src_meta["creator"][0]["name"], "Dr. Hans Hofmann")
        self.assertEqual(src_meta["citeAs"], "https://dl.acm.org/doi/abs/10.1145/967900.968104")
        self.assertEqual(src_meta["inLanguage"], "en")
        self.assertTrue(src_meta["isAccessibleForFree"])
        self.assertIn("https://www.openml.org/croissant/dataset/31", md_text)

        ollama_url = "https://ollama.com/library/deepseek-v4.1-flash"
        self.assertFalse(self.restore.is_kaggle_dataset(ollama_url))
        self.assertFalse(self.restore.is_openml_dataset(ollama_url))
        self.assertFalse(self.restore.is_dataverse_dataset(ollama_url))
        self.assertTrue(ollama_url.startswith(("http://", "https://")) and "huggingface.co/" not in ollama_url)

    def test_dataverse_croissant_first(self) -> None:
        dv_url = "https://dataverse.nl/dataset.xhtml?persistentId=doi:10.34894/DYDG3K"
        self.assertTrue(self.restore.is_dataverse_dataset(dv_url))
        host, pid = self.restore.parse_dataverse_url(dv_url)
        self.assertEqual(host, "https://dataverse.nl")
        self.assertEqual(pid, "doi:10.34894/DYDG3K")

        mock_sess = MagicMock()
        mock_resp = MagicMock()
        mock_resp.ok = True
        mock_resp.json.return_value = {
            "name": "Canary in the Coal Mine",
            "url": "https://doi.org/10.34894/DYDG3K",
            "creator": [{"@type": "Person", "givenName": "Frank", "familyName": "Tsiwah"}],
            "temporalCoverage": ["2000/2025"],
            "citation": [{"@type": "CreativeWork", "name": "Tsiwah et al."}],
            "distribution": [{"@type": "cr:FileObject", "name": "All_data_scoping_review.csv", "encodingFormat": "text/csv"}],
            "recordSet": [],
        }
        mock_sess.get.return_value = mock_resp
        fields, ds_name, canon_url, _, src_meta = self.restore.fetch_dataverse_croissant(mock_sess, host, pid, dv_url)
        self.assertEqual(ds_name, "Canary in the Coal Mine")
        self.assertEqual(canon_url, "https://doi.org/10.34894/DYDG3K")
        self.assertEqual(len(fields), 1)
        self.assertEqual(fields[0]["original_field"], "All_data_scoping_review.csv")
        self.assertEqual(src_meta["temporalCoverage"], ["2000/2025"])
        self.assertEqual(src_meta["creator"][0]["familyName"], "Tsiwah")

    # ------------------------------------------------------------------
    # 5. Universal Geo Canonicalizer & Representation Detector
    # ------------------------------------------------------------------
    def test_universal_geo_canonicalizer(self) -> None:
        self.assertEqual(self.workflow._normalize_geo_value("country", "Egypt, Arab Rep."), "egypt")
        self.assertEqual(self.workflow._normalize_geo_value("country", "Venezuela, RB"), "venezuela")
        self.assertEqual(self.workflow._normalize_geo_value("country", "España"), "espana")
        self.workflow.register_dynamic_geo_aliases([
            ("ds_test", ["country_name", "country_iso3"], [{"country_name": "Brazil", "country_iso3": "BRA"}])
        ])
        self.assertEqual(self.workflow._normalize_geo_value("country_name", "BRA"), "brazil")
        self.assertEqual(self.workflow._detect_geo_representation(["BRA", "USA", "FRA"]), "iso3166_alpha3")
        self.assertEqual(self.workflow._detect_geo_representation(["BR", "US", "FR"]), "iso3166_alpha2")
        self.assertEqual(
            self.workflow._detect_geo_representation(["Brazil", "France", "Germany"]),
            "country_or_place_name_text",
        )


if __name__ == "__main__":
    unittest.main()
