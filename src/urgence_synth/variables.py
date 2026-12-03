# Variables de l'or calculées avec l'information disponible à la fin du jour d-1, et découpage temporel.
import pandas as pd

from urgence_synth.contrat import DAY_COUNT, MAX_LAG, SPLIT_DAYS, START_DATE

FEATURE_COLUMNS = ("site_code", "weekday", "lag1", "lag7", "mean_7d")
CATEGORICAL_FEATURES = ("site_code", "weekday")
NUMERIC_FEATURES = ("lag1", "lag7", "mean_7d")
TARGET_COLUMN = "target"
GOLD_COLUMNS = ("visit_date", "site_code", "day_index", "weekday", "lag1", "lag7", "mean_7d", "target", "target_row_version")


def build_gold(silver):
    """Construit l'or : cible du jour d, retards et moyenne d-7 à d-1 calculée après décalage."""
    frame = silver[["visit_date", "site_code", "visites_total", "row_version"]].copy()
    frame["visit_date"] = pd.to_datetime(frame["visit_date"])
    frame = frame.sort_values(["site_code", "visit_date"]).reset_index(drop=True)
    frame["day_index"] = (frame["visit_date"] - pd.Timestamp(START_DATE)).dt.days + 1
    counts = frame.groupby("site_code")["day_index"].agg(["count", "min", "max"])
    assert (counts["count"] == DAY_COUNT).all() and (counts["min"] == 1).all() and (counts["max"] == DAY_COUNT).all(), (
        "Série incomplète : chaque site doit couvrir les 728 jours sans trou."
    )
    visits = frame.groupby("site_code")["visites_total"]
    frame["lag1"] = visits.shift(1)
    frame["lag7"] = visits.shift(7)
    frame["mean_7d"] = visits.transform(lambda series: series.shift(1).rolling(7, min_periods=7).mean())
    frame["weekday"] = frame["visit_date"].dt.dayofweek
    frame["target"] = frame["visites_total"]
    frame["target_row_version"] = frame["row_version"]
    gold = frame[frame["day_index"] > MAX_LAG].copy()
    for name in ("lag1", "lag7"):
        gold[name] = gold[name].astype("int64")
    gold["mean_7d"] = gold["mean_7d"].round(6)
    gold["visit_date"] = gold["visit_date"].dt.strftime("%Y-%m-%d")
    return gold[list(GOLD_COLUMNS)].sort_values(["visit_date", "site_code"]).reset_index(drop=True)


def split_name(day_index):
    """Retourne l'ensemble du découpage temporel d'un jour cible."""
    for name, (first, last) in SPLIT_DAYS.items():
        if first <= day_index <= last:
            return name
    raise ValueError(f"Jour cible {day_index} hors du découpage.")


def split_temporal(gold):
    """Découpe l'or par jour cible, jamais aléatoirement."""
    names = gold["day_index"].map(split_name)
    return {name: gold[names == name].reset_index(drop=True) for name in SPLIT_DAYS}
