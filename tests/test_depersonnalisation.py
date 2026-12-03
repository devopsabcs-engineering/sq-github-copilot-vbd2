# Dépersonnalisation : sel obligatoire, empreinte HMAC-SHA256, aucun motif résiduel en argent et en or.
import hashlib
import hmac
import re
from pathlib import Path

import pandas as pd
import pytest

from urgence_synth.assertions import assert_gold_layer, assert_no_sensitive_values, assert_silver_layer
from urgence_synth.contrat import SALT_ENV_VAR
from urgence_synth.depersonnalisation import depersonalize, pseudonymize, resolve_salt
from urgence_synth.motifs import FORBIDDEN_ID_PATTERN, count_leaks

REPO_ROOT = Path(__file__).resolve().parents[1]
SCANNED_SUFFIXES = {".py", ".yml", ".yaml", ".md", ".json", ".csv", ".ps1", ".tmdl", ".pbism", ".txt", ".toml", ".platform"}
SKIPPED_PARTS = {".venv", ".git", "site", "__pycache__", ".pytest_cache", "node_modules"}


@pytest.mark.parametrize("value", [None, "", "   "])
def test_sel_absent_refuse(monkeypatch, value):
    monkeypatch.delenv(SALT_ENV_VAR, raising=False)
    with pytest.raises(ValueError, match="Sel de pseudonymisation absent"):
        resolve_salt(value)


def test_sel_lu_dans_la_variable_d_environnement(monkeypatch):
    monkeypatch.setenv(SALT_ENV_VAR, "sel-env")
    assert resolve_salt() == "sel-env"


def test_depersonnalisation_refuse_sans_sel(monkeypatch, result):
    monkeypatch.delenv(SALT_ENV_VAR, raising=False)
    frame = result["lot1"].head(3)
    with pytest.raises(ValueError):
        depersonalize(frame, "")


def test_empreinte_hmac_sha256(salt):
    values = pd.Series(["OP01", "OP02"])
    expected = [hmac.new(salt.encode(), item.encode(), hashlib.sha256).hexdigest() for item in values]
    assert list(pseudonymize(values, salt)) == expected
    assert list(pseudonymize(values, "autre-sel")) != expected


def test_argent_sans_note_ni_fuite(result):
    assert_silver_layer(result["silver"], expected_rows=2912)
    assert_silver_layer(result["silver_lot1"], expected_rows=2800)
    assert count_leaks(result["lot1"])["rows_with_leak"] == 30


def test_or_sans_note_ni_fuite(result):
    assert_gold_layer(result["gold"])


def test_quarantaine_sans_note(result):
    assert "note_saisie" not in result["quarantine"].columns
    assert "saisi_par" not in result["quarantine"].columns


def test_assertions_echouent_sur_le_bronze(result):
    with pytest.raises(AssertionError):
        assert_silver_layer(result["lot1"])
    with pytest.raises(AssertionError):
        assert_no_sensitive_values(result["lot1"])


def test_aucun_motif_interdit_dans_les_couches(result):
    pattern = re.compile(FORBIDDEN_ID_PATTERN)
    for name in ("lot1", "lot2", "silver", "quarantine", "gold"):
        text = result[name].to_csv(index=False)
        assert not pattern.search(text), f"Motif interdit trouvé dans {name}."


def test_aucun_motif_interdit_dans_le_depot():
    pattern = re.compile(FORBIDDEN_ID_PATTERN)
    offenders = []
    for path in REPO_ROOT.rglob("*"):
        if not path.is_file() or SKIPPED_PARTS.intersection(path.relative_to(REPO_ROOT).parts):
            continue
        if path.suffix.lower() not in SCANNED_SUFFIXES and path.name not in {".amlignore", ".gitignore"}:
            continue
        if pattern.search(path.read_text(encoding="utf-8", errors="ignore")):
            offenders.append(str(path.relative_to(REPO_ROOT)))
    assert offenders == []
