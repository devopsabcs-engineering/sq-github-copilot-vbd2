# Or : variables calculées avec l'information de d-1, découpage temporel et absence de fuite de cible.
import pandas as pd

from urgence_synth.contrat import CORRECTION_DAYS, SPLIT_DAYS
from urgence_synth.variables import FEATURE_COLUMNS, build_gold, split_temporal


def test_or_et_decoupage(result):
    gold = result["gold"]
    assert len(gold) == 2884
    assert gold["day_index"].min() == 8 and gold["day_index"].max() == 728
    splits = split_temporal(gold)
    assert {name: len(frame) for name, frame in splits.items()} == {"train": 2156, "validation": 364, "test": 364}
    for name, (first, last) in SPLIT_DAYS.items():
        assert splits[name]["day_index"].between(first, last).all()
    assert splits["train"]["day_index"].max() < splits["validation"]["day_index"].min()
    assert splits["validation"]["day_index"].max() < splits["test"]["day_index"].min()


def test_definition_des_variables(result):
    silver = result["silver"].copy()
    silver["day_index"] = (silver["visit_date"] - silver["visit_date"].min()).dt.days + 1
    visits = silver.set_index(["site_code", "day_index"])["visites_total"]
    row = result["gold"].iloc[500]
    site, day = row["site_code"], int(row["day_index"])
    assert row["target"] == visits[(site, day)]
    assert row["lag1"] == visits[(site, day - 1)]
    assert row["lag7"] == visits[(site, day - 7)]
    expected_mean = sum(visits[(site, day - offset)] for offset in range(1, 8)) / 7
    assert abs(row["mean_7d"] - round(expected_mean, 6)) < 1e-9
    assert row["weekday"] == pd.Timestamp(row["visit_date"]).dayofweek


def test_absence_de_fuite_de_cible(result):
    silver = result["silver"].copy()
    baseline = build_gold(silver)
    future_day = pd.Timestamp("2025-06-15")
    mask = (silver["visit_date"] == future_day) & (silver["site_code"] == "S02")
    assert mask.sum() == 1
    silver.loc[mask, "visites_total"] += 1000
    perturbed = build_gold(silver)
    cutoff = future_day.strftime("%Y-%m-%d")
    past = baseline["visit_date"] <= cutoff
    columns = list(FEATURE_COLUMNS)
    pd.testing.assert_frame_equal(baseline.loc[past, columns], perturbed.loc[past, columns])
    changed_target = (baseline["target"] != perturbed["target"]) & past
    assert changed_target.sum() == 1


def test_corrections_dans_le_test_en_row_version_2(result):
    splits = split_temporal(result["gold"])
    corrected = splits["test"][splits["test"]["day_index"].isin(CORRECTION_DAYS)]
    assert len(corrected) == 20
    assert (corrected["target_row_version"] == 2).all()
