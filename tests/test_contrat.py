# Comptes du contrat de données observés sur la chaîne locale.
import datetime as dt

from urgence_synth import contrat
from urgence_synth.contrat import day_to_date


def test_constantes_du_contrat():
    assert contrat.DAY_COUNT == 728
    assert day_to_date(1).isoformat() == "2024-01-01"
    assert day_to_date(728).isoformat() == "2025-12-28"
    assert contrat.SITES == ("S01", "S02", "S03", "S04")
    assert contrat.LOT1_CLEAN_ROWS == 2800
    assert contrat.LOT1_ROWS == 2860
    assert contrat.LOT2_NEW_ROWS == 112
    assert contrat.LOT2_UPDATES == 20
    assert contrat.LOT2_ROWS == 132
    assert contrat.BRONZE_ROWS == 2992
    assert contrat.SILVER_ROWS == 2912
    assert contrat.QUARANTINE_ROWS == 60
    assert contrat.GOLD_ROWS == 2884
    assert sum(contrat.SPLIT_ROWS.values()) == contrat.GOLD_ROWS


def test_comptes_du_bronze(counts):
    assert counts["bronze_lot1"] == 2860
    assert counts["bronze_lot2"] == 132
    assert counts["bronze_total"] == 2992


def test_fuites_du_lot1(counts):
    assert counts["leaks"] == {"fictif_name": 10, "fake_test_id": 10, "example_email": 10, "rows_with_leak": 30}


def test_comptes_des_couches(counts):
    assert counts["silver_lot1"] == 2800
    assert counts["quarantine"] == 60
    assert counts["lot2_inserted"] == 112
    assert counts["lot2_updated"] == 20
    assert counts["silver"] == 2912
    assert counts["gold"] == 2884
    assert counts["splits"] == {"train": 2156, "validation": 364, "test": 364}


def test_rejeu_du_lot2_sans_effet(counts):
    assert counts["replay_inserted"] == 0
    assert counts["replay_updated"] == 0


def test_generateur_deterministe(result):
    from urgence_synth.generation import generate_batches

    lot1, lot2 = generate_batches()
    assert lot1.equals(result["lot1"])
    assert lot2.equals(result["lot2"])


def test_lot2_composition(result):
    lot2 = result["lot2"]
    corrections = lot2[lot2["row_version"] == "2"]
    assert len(corrections) == 20
    days = sorted({contrat.date_to_day(dt.date.fromisoformat(value)) for value in corrections["visit_date"]})
    assert days == list(contrat.CORRECTION_DAYS)
    assert (lot2["batch_id"] == "2").all()
