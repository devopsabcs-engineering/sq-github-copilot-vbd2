# Notebooks générés et points de contrôle : code incorporé identique au paquet, tests rouges sur le bronze.
import hashlib
import importlib.util
from pathlib import Path

import pandas as pd
import pytest

from urgence_synth.assertions import assert_gold_layer, assert_quarantine_layer, assert_silver_layer
from urgence_synth.contrat import SALT_ENV_VAR
from urgence_synth.generation import generate_batches, write_bronze_csv
from urgence_synth.modeles import evaluate_models

REPO_ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("construire_notebooks", REPO_ROOT / "scripts" / "construire_notebooks.py")
builder = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(builder)


def _cells(path):
    return builder.parse_notebook(path.read_text(encoding="utf-8"))


def _run(cells, files_root, tables_root, salt=""):
    """Exécute les cellules dans l'ordre ; les paramètres sont remplacés après la cellule de paramètres."""
    namespace = {}
    for cell in cells:
        exec(compile(cell, "<cellule>", "exec"), namespace)
        if cell.startswith(builder.PARAMETERS_MARKER):
            namespace.update(files_root=str(files_root), tables_root=str(tables_root), write_tables=False, pseudo_salt=salt)
    return namespace


@pytest.fixture(scope="module")
def bronze_dir(tmp_path_factory):
    target = tmp_path_factory.mktemp("bronze")
    write_bronze_csv(target)
    return target


def test_notebooks_a_jour():
    assert builder.write_notebooks(check=True) == []


@pytest.mark.parametrize(
    ("path", "modules"),
    [(builder.STARTER_NOTEBOOK, builder.STARTER_MODULES), (builder.SOLUTION_NOTEBOOK, builder.SOLUTION_MODULES)],
)
def test_code_incorpore_identique_au_paquet(path, modules):
    text = path.read_text(encoding="utf-8")
    assert "from urgence_synth" not in text and "import urgence_synth" not in text
    embedded = [cell for cell in _cells(path) if cell.startswith("# Module incorporé")]
    assert embedded == [builder.embed_module(name) for name in modules]


def test_metadonnees_lakehouse_remplacables():
    for path in (builder.STARTER_NOTEBOOK, builder.SOLUTION_NOTEBOOK):
        text = path.read_text(encoding="utf-8")
        assert builder.LAKEHOUSE_ID_PLACEHOLDER in text and builder.WORKSPACE_ID_PLACEHOLDER in text


def test_depart_echoue_sur_le_bronze(bronze_dir, tmp_path):
    cells = _cells(builder.STARTER_NOTEBOOK)
    test_cells = [cell for cell in cells if cell.startswith(builder.TEST_CELL_MARKER)]
    assert len(test_cells) == 3
    assert sum("# À COMPLÉTER" in cell for cell in cells) == 4
    namespace = _run([cell for cell in cells if cell not in test_cells], bronze_dir, tmp_path)
    for cell in test_cells:
        with pytest.raises(AssertionError):
            exec(compile(cell, "<test>", "exec"), namespace)


def test_depart_reussit_avec_les_couches_de_reference(result, bronze_dir, tmp_path):
    cells = _cells(builder.STARTER_NOTEBOOK)
    test_cells = [cell for cell in cells if cell.startswith(builder.TEST_CELL_MARKER)]
    namespace = _run([cell for cell in cells if cell not in test_cells], bronze_dir, tmp_path)
    quarantine = result["quarantine"]
    namespace.update(
        silver_lot1=result["silver_lot1"],
        quarantine_lot1=quarantine[quarantine["batch_id"] == 1],
        silver=result["silver"],
        inserted=result["counts"]["lot2_inserted"],
        updated=result["counts"]["lot2_updated"],
        gold=result["gold"],
    )
    for cell in test_cells:
        exec(compile(cell, "<test>", "exec"), namespace)


def test_solution_execute_localement(result, salt, bronze_dir, tmp_path):
    namespace = _run(_cells(builder.SOLUTION_NOTEBOOK), bronze_dir, tmp_path, salt=salt)
    assert len(namespace["silver"]) == 2912
    assert len(namespace["quarantine"]) == 60
    pd.testing.assert_frame_equal(namespace["gold"], result["gold"])


def test_solution_refuse_sans_sel(monkeypatch, bronze_dir, tmp_path):
    monkeypatch.delenv(SALT_ENV_VAR, raising=False)
    with pytest.raises(ValueError, match="Sel de pseudonymisation absent"):
        _run(_cells(builder.SOLUTION_NOTEBOOK), bronze_dir, tmp_path, salt="")


def _checkpoint(folder, name):
    return builder.CHECKPOINT_DIR / folder / name


def test_empreintes_dans_la_provenance():
    provenance = builder.PROVENANCE_FILE.read_text(encoding="utf-8")
    for folder, names in builder.CHECKPOINTS.items():
        for name in names:
            path = _checkpoint(folder, name)
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            assert f"| `lab/solution/{folder}/{name}` | `{digest}` |" in provenance


def test_bronze_versionne_egal_au_generateur():
    lot1, lot2 = generate_batches()
    for frame, name in ((lot1, "bronze_lot1.csv"), (lot2, "bronze_lot2.csv")):
        expected = frame.to_csv(index=False, lineterminator="\n").encode("utf-8")
        assert _checkpoint("f1", name).read_bytes() == expected


def _read(folder, name):
    return pd.read_csv(_checkpoint(folder, name), dtype={"site_code": str})


def test_points_de_controle_argent_et_or(result):
    assert_silver_layer(_read("f2", "silver_lot1.csv"), expected_rows=2800)
    assert_quarantine_layer(_read("f2", "quarantine_lot1.csv"), expected_rows=60)
    assert_silver_layer(_read("f3", "silver_urgence.csv"), expected_rows=2912)
    assert_quarantine_layer(_read("f3", "quarantine_urgence.csv"), expected_rows=60)
    gold = _read("f4", "gold_urgence.csv")
    assert_gold_layer(gold)
    expected = result["gold"].to_csv(index=False, lineterminator="\n").encode("utf-8")
    assert _checkpoint("f4", "gold_urgence.csv").read_bytes() == expected


def test_metriques_versionnees(result):
    _, metrics = evaluate_models(result["gold"])
    expected = metrics.to_csv(index=False, lineterminator="\n").encode("utf-8")
    assert _checkpoint("f5", "metriques.csv").read_bytes() == expected
