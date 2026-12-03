# Médaillon : quarantaine à motif principal unique, fusion conditionnée sur row_version et rejeu idempotent.
import pandas as pd

from urgence_synth.assertions import assert_quarantine_layer
from urgence_synth.contrat import CORRECTION_DAYS, DEFECT_COUNTS, day_to_date
from urgence_synth.medaillon import merge_batch, quarantine_reasons, to_silver


def test_quarantaine_par_motif(result, counts):
    assert counts["quarantine_by_reason"] == DEFECT_COUNTS
    assert_quarantine_layer(result["quarantine"], expected_rows=60)
    assert set(result["quarantine"]["batch_id"]) == {1}


def test_motif_principal_selon_la_priorite():
    bronze = pd.DataFrame(
        {
            "source_row": ["1", "2", "3"],
            "batch_id": ["1", "1", "1"],
            "row_version": ["1", "1", "1"],
            "visit_date": ["2024-02-30", "2024-01-02", "2024-01-03"],
            "site_code": ["S99", "S99", "S01"],
            "visites_total": ["-5", "-5", "-5"],
            "admissions": ["9", "9", "9"],
            "civieres_occupees_8h": ["1", "1", "1"],
            "note_saisie": ["", "", ""],
            "saisi_par": ["OP01", "OP01", "OP01"],
        }
    )
    assert list(quarantine_reasons(bronze)) == ["invalid_date", "unknown_site", "negative_visits"]


def test_premiere_copie_conservee(result):
    lot1 = result["lot1"]
    duplicates = result["quarantine"][result["quarantine"]["quarantine_reason"] == "exact_duplicate"]
    content = [name for name in lot1.columns if name != "source_row"]
    rows = lot1.set_index(lot1["source_row"].astype(int))
    for source_row in duplicates["source_row"]:
        copy = rows.loc[source_row, content]
        earlier = rows[(rows.index < source_row) & (rows[content] == copy).all(axis=1)]
        assert len(earlier) >= 1


def test_corrections_en_row_version_2(result):
    silver = result["silver"]
    days = [pd.Timestamp(day_to_date(day)) for day in CORRECTION_DAYS]
    corrected = silver[silver["visit_date"].isin(days)]
    assert len(corrected) == 20
    assert (corrected["row_version"] == 2).all()
    assert (corrected["batch_id"] == 2).all()
    assert (silver[~silver["visit_date"].isin(days)]["row_version"] == 1).all()


def test_version_anterieure_ignoree(result, salt):
    silver = result["silver"]
    stale, _ = to_silver(result["lot1"], salt)
    merged, inserted, updated = merge_batch(silver, stale)
    assert (inserted, updated) == (0, 0)
    pd.testing.assert_frame_equal(merged, silver)
