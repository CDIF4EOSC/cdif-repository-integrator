#!/usr/bin/env python3
"""
Unit test suite for all CLI scripts in sci-cdif / cdif-repository-integrator.
Runs completely offline (no Ollama, Qdrant, or Hugging Face network calls required).

Run with:
  python3 -m unittest discover -s tests -v
  # or
  pytest tests/ -v
"""

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import MagicMock, patch

import numpy as np

REPO_ROOT = Path(__file__).resolve().parent.parent
CLI_DIR = REPO_ROOT / "cli"
sys.path.insert(0, str(CLI_DIR))

import build_cdif_gnn
import es_to_gnn


def _load_mod(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, CLI_DIR / filename)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


cdif_explorer = _load_mod("cdif_explorer_test", "cdif-explorer.py")
cdif_discovery = _load_mod("cdif_discovery_test", "cdif-discovery.py")
cdif_gaps = _load_mod("cdif_gaps_test", "cdif-gaps.py")
cdif_audit = _load_mod("cdif_audit_test", "cdif-audit.py")
cdif_vocabularies = _load_mod("cdif_vocabularies_test", "cdif-vocabularies.py")


def _make_synthetic_hf_dir(tmpdir: Path):
    """Create a tiny synthetic embeddings.safetensors + metadata.parquet + config.json."""
    from safetensors.numpy import save_file
    import pyarrow as pa
    import pyarrow.parquet as pq

    # 6 orthogonal-ish 8-dim vectors across 2 datasets
    H_raw = np.array([
        [1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],  # ds1: water temp
        [0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],  # ds1: pH
        [0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0],  # ds1: dissolved oxygen
        [0.95, 0.05, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],  # ds2: temp_water
        [0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0],  # ds2: GDP
        [0.0, 0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0],  # ds2: population
    ], dtype=np.float32)
    norms = np.linalg.norm(H_raw, axis=1, keepdims=True)
    H_raw = H_raw / norms
    H_gnn = H_raw.copy()

    rows = [
        {"point_id": "1", "index_name": "cdif", "chunk_pos": 0, "doc_id": "https://doi.org/10.1/ds1#t",
         "dataset_id": "https://doi.org/10.1/ds1", "dataset_name": "Water Quality Study",
         "variable_name": "Water temperature", "unit": "°C", "data_type": "xsd:double",
         "node_types": '["InstanceVariable"]', "text": "Name: Water temperature", "valid_at": "", "content_url": "https://doi.org/10.1/ds1"},
        {"point_id": "2", "index_name": "cdif", "chunk_pos": 1, "doc_id": "https://doi.org/10.1/ds1#ph",
         "dataset_id": "https://doi.org/10.1/ds1", "dataset_name": "Water Quality Study",
         "variable_name": "pH", "unit": "", "data_type": "xsd:double",
         "node_types": '["InstanceVariable"]', "text": "Name: pH", "valid_at": "", "content_url": "https://doi.org/10.1/ds1"},
        {"point_id": "3", "index_name": "cdif", "chunk_pos": 2, "doc_id": "https://doi.org/10.1/ds1#do",
         "dataset_id": "https://doi.org/10.1/ds1", "dataset_name": "Water Quality Study",
         "variable_name": "Dissolved oxygen", "unit": "mg/L", "data_type": "xsd:double",
         "node_types": '["InstanceVariable"]', "text": "Name: Dissolved oxygen", "valid_at": "", "content_url": "https://doi.org/10.1/ds1"},
        {"point_id": "4", "index_name": "cdif", "chunk_pos": 3, "doc_id": "https://doi.org/10.1/ds2#tw",
         "dataset_id": "https://doi.org/10.1/ds2", "dataset_name": "Socio-Economic Study",
         "variable_name": "temp_water", "unit": "°C", "data_type": "xsd:double",
         "node_types": '["InstanceVariable"]', "text": "Name: temp_water", "valid_at": "", "content_url": "https://doi.org/10.1/ds2"},
        {"point_id": "5", "index_name": "cdif", "chunk_pos": 4, "doc_id": "https://doi.org/10.1/ds2#gdp",
         "dataset_id": "https://doi.org/10.1/ds2", "dataset_name": "Socio-Economic Study",
         "variable_name": "GDP", "unit": "USD", "data_type": "xsd:double",
         "node_types": '["InstanceVariable"]', "text": "Name: GDP", "valid_at": "", "content_url": "https://doi.org/10.1/ds2"},
        {"point_id": "6", "index_name": "cdif", "chunk_pos": 5, "doc_id": "https://doi.org/10.1/ds2#pop",
         "dataset_id": "https://doi.org/10.1/ds2", "dataset_name": "Socio-Economic Study",
         "variable_name": "Population", "unit": "", "data_type": "xsd:integer",
         "node_types": '["InstanceVariable"]', "text": "Name: Population", "valid_at": "", "content_url": "https://doi.org/10.1/ds2"},
    ]

    save_file({"H_gnn": H_gnn, "H_raw": H_raw}, str(tmpdir / "embeddings.safetensors"))
    pq.write_table(pa.Table.from_pylist(rows), tmpdir / "metadata.parquet")
    (tmpdir / "config.json").write_text(json.dumps({"num_vectors": 6, "vector_dim": 8}), encoding="utf-8")
    return H_gnn, H_raw, rows


class TestCLISmokeHelp(unittest.TestCase):
    """Verify every CLI script executes --help with exit code 0."""

    SCRIPTS = [
        "cdif-explorer.py",
        "cdif-discovery.py",
        "cdif-gaps.py",
        "cdif-audit.py",
        "cdif-vocabularies.py",
        "cdif-hypothesis.py",
        "cdif-multilingual.py",
        "cdif-bridge.py",
        "cdif-hf-restore.py",
        "es_to_gnn.py",
        "build_cdif_gnn.py",
    ]

    def test_all_scripts_help(self):
        for script in self.SCRIPTS:
            with self.subTest(script=script):
                res = subprocess.run(
                    [sys.executable, str(CLI_DIR / script), "--help"],
                    capture_output=True,
                    text=True,
                    timeout=15,
                )
                self.assertEqual(res.returncode, 0, msg=f"{script} failed: {res.stderr}")
                self.assertIn("usage:", res.stdout.lower())


class TestUnitsQUDTAndCDIF(unittest.TestCase):
    """Test QUDT offline lookup, pint unit conversions, GNN propagation, and CDIF 1.1 rendering."""

    def test_qudt_case_sensitive_lookup(self):
        self.assertEqual(es_to_gnn._lookup_qudt_uri("s"), "http://qudt.org/vocab/unit/SEC")
        self.assertEqual(es_to_gnn._lookup_qudt_uri("S"), "http://qudt.org/vocab/unit/S")
        self.assertEqual(es_to_gnn._lookup_qudt_uri("°C"), "http://qudt.org/vocab/unit/DEG_C")
        self.assertEqual(es_to_gnn._lookup_qudt_uri("psi"), "http://qudt.org/vocab/unit/PSI")
        self.assertEqual(es_to_gnn._lookup_qudt_uri("m3/s"), "http://qudt.org/vocab/unit/M3-PER-SEC")
        self.assertEqual(es_to_gnn._lookup_qudt_uri("years"), "http://qudt.org/vocab/unit/YR")

    def test_temperature_conversion(self):
        norm, eqs = es_to_gnn._normalize_unit_and_equivalents("Celcius", 23.5)
        self.assertEqual(norm, "°C")
        by_u = {e["schema:unitText"]: e for e in eqs}
        self.assertAlmostEqual(by_u["K"]["schema:value"], 296.65, places=2)
        self.assertAlmostEqual(by_u["°F"]["schema:value"], 74.3, places=2)
        self.assertEqual(by_u["K"]["schema:unitCode"], "http://qudt.org/vocab/unit/K")

    def test_pint_candidate_filtering(self):
        norm, eqs = es_to_gnn._normalize_unit_and_equivalents("psi", 14.7, ["bar", "kPa", "ng/L"])
        self.assertEqual(norm, "psi")
        units = {e["schema:unitText"] for e in eqs}
        self.assertIn("bar", units)
        self.assertIn("kPa", units)
        self.assertNotIn("ng/L", units)

    def test_build_gnn_and_cdif_jsonld(self):
        nodes = [
            {"doc_id": "d#1", "dataset_id": "https://example.org/d", "variable_name": "temp"},
            {"doc_id": "d#2", "dataset_id": "https://example.org/d", "variable_name": "salinity"},
        ]
        H_raw = np.array([[1.0, 0.0, 0.0], [0.8, 0.6, 0.0]], dtype=np.float32)
        H_gnn, stats = es_to_gnn.build_gnn(H_raw, nodes, layers=2, alpha=0.5, knn=1)
        self.assertEqual(H_gnn.shape, (2, 3))
        self.assertAlmostEqual(float(np.linalg.norm(H_gnn[0])), 1.0, places=5)
        self.assertEqual(stats["nodes"], 2)

        cdif_doc = es_to_gnn.build_cdif_jsonld({
            "query": "air temp",
            "study_design_variables": [{
                "original_field": "t_air",
                "canonical_variable": "Air temperature",
                "definition": "Mean air temperature",
                "value": 23.5,
                "unit": "Celcius",
                "data_type": "xsd:double",
                "source_dataset": "https://example.org/d",
                "transformation": "None",
            }],
        })
        self.assertEqual(cdif_doc["dct:conformsTo"], "https://w3id.org/cdif/core/1.1")
        v0 = cdif_doc["schema:variableMeasured"][0]
        self.assertEqual(v0["schema:value"], 23.5)
        self.assertEqual(v0["schema:unitText"], "°C")
        self.assertEqual(v0["schema:unitCode"], "http://qudt.org/vocab/unit/DEG_C")
        self.assertEqual(v0["cdif:physicalDataType"], "xsd:double")
        self.assertTrue(len(v0["schema:additionalProperty"]) >= 2)


class TestExplorerDiscoveryAuditVocabGaps(unittest.TestCase):
    """Test cdif-explorer, cdif-discovery, cdif-audit, cdif-gaps, cdif-vocabularies, and build_cdif_gnn."""

    def test_explorer_weights_linking_and_unit_prediction(self):
        with tempfile.TemporaryDirectory() as td:
            _make_synthetic_hf_dir(Path(td))
            H_gnn, H_raw, meta, cfg = cdif_explorer.load_hf_weights(weights_dir=td)
            self.assertEqual(len(meta), 6)
            self.assertEqual(H_raw.shape, (6, 8))
            self.assertEqual(meta[0]["variable_name"], "Water temperature")

            design_vars = [{"original_field": "T_w", "canonical_variable": "Water temp", "definition": "", "unit": ""}]
            fake_q = np.array([[1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0]], dtype=np.float32)

            with patch.object(cdif_explorer, "embed_texts_local", return_value=fake_q):
                n_u = cdif_explorer.predict_units_from_hf_weights(None, H_raw, meta, design_vars, "http://localhost")
                self.assertEqual(n_u, 1)
                self.assertEqual(design_vars[0]["unit"], "°C")

                n_l = cdif_explorer.enrich_variables_from_hf_weights(None, H_raw, meta, design_vars, "http://localhost", threshold=0.7)
                self.assertEqual(n_l, 1)
                self.assertIn("Water temperature", design_vars[0]["aliases"])

    def test_explorer_csv_inspection(self):
        csv_body = "Country,Year,Temp\nNL,2020,12.5\nDE,2021,11.2\n"
        mock_sess = MagicMock()
        mock_resp = MagicMock()
        mock_resp.text = csv_body
        mock_sess.get.return_value = mock_resp

        nodes, ds_name = cdif_explorer.fetch_dataset_url_variables(mock_sess, "https://example.org/climate.csv")
        self.assertEqual(ds_name, "climate")
        self.assertEqual([n["variable_name"] for n in nodes], ["Country", "Year", "Temp"])
        self.assertEqual([n["data_type"] for n in nodes], ["xsd:string", "xsd:integer", "xsd:double"])

    def test_discovery_pool_and_maxsim(self):
        with tempfile.TemporaryDirectory() as td:
            _make_synthetic_hf_dir(Path(td))
            H_gnn, H_raw, meta, _ = cdif_explorer.load_hf_weights(weights_dir=td)

            fps, ds_list = cdif_discovery.pool_reference_datasets(H_gnn, meta, min_vars=2)
            self.assertEqual(len(ds_list), 2)
            self.assertEqual(fps.shape, (2, 8))

            Q = np.array([
                [1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
                [0.0, 1.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0],
            ], dtype=np.float32)
            matches, n_ds = cdif_discovery.maxsim_reference_datasets(H_raw, meta, Q, ["water temp", "pH"], min_vars=2, top_k=2)
            self.assertEqual(n_ds, 2)
            self.assertEqual(matches[0]["dataset_id"], "https://doi.org/10.1/ds1")
            self.assertGreater(matches[0]["similarity"], matches[1]["similarity"])

    def test_audit_helpers(self):
        self.assertEqual(cdif_audit._dtype_family("xsd:double"), "numeric")
        self.assertEqual(cdif_audit._dtype_family("xsd:string"), "string")
        self.assertEqual(cdif_audit._dtype_family("xsd:date"), "temporal")
        ureg = es_to_gnn._get_pint_ureg()
        self.assertTrue(cdif_audit._units_compatible(ureg, "°C", "K"))
        self.assertTrue(cdif_audit._units_compatible(ureg, "psi", "bar"))
        self.assertFalse(cdif_audit._units_compatible(ureg, "°C", "mg/L"))

    def test_gaps_normalization(self):
        self.assertEqual(cdif_gaps._norm_label("  Water_Temp (°C) "), "water temp c")
        self.assertIn("lat", cdif_gaps._GENERIC_COLS)

    def test_vocab_gnn_unit_propagation(self):
        H = np.array([[1.0, 0.0], [0.98, 0.2], [0.0, 1.0]], dtype=np.float32)
        H = H / np.linalg.norm(H, axis=1, keepdims=True)
        terms = [
            {"vocab": "CF-StandardName", "uri": "u1", "label": "sea water temp", "unit": "K"},
            {"vocab": "QUDT-QuantityKind", "uri": "u2", "label": "water temp", "unit": ""},
            {"vocab": "DarwinCore", "uri": "u3", "label": "recordedBy", "unit": ""},
        ]
        filled = cdif_vocabularies._propagate_missing_units_gnn(H, terms, threshold=0.72, top_k=2)
        self.assertEqual(filled, 1)
        self.assertEqual(terms[1]["unit"], "K")
        self.assertEqual(terms[2]["unit"], "")

    def test_build_cdif_gnn_iter_shards(self):
        nt_lines = (
            '<https://ex.org/v1> <http://www.w3.org/1999/02/22-rdf-syntax-ns#type> <http://ddialliance.org/Specification/DDI-CDI/1.0/RDF/InstanceVariable> .\n'
            '<https://ex.org/v1> <http://schema.org/name> "Water temperature" .\n'
            '<https://ex.org/v1> <http://schema.org/unitText> "°C" .\n'
            '<https://ex.org/nonvar> <http://schema.org/name> "Dataset A" .\n'
        )
        with tempfile.TemporaryDirectory() as td:
            nt_path = Path(td) / "sample.nt"
            nt_path.write_text(nt_lines, encoding="utf-8")
            shards = list(build_cdif_gnn.iter_record_shards(nt_path, shard_size=10, only_variables=True, max_buffered=100))
            self.assertEqual(len(shards), 1)
            records, _, _ = shards[0]
            self.assertEqual(len(records), 1)
            self.assertEqual(records[0]["variable_name"], "Water temperature")


if __name__ == "__main__":
    unittest.main()
