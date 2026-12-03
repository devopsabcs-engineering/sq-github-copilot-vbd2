# Médaillon : bronze brut, quarantaine à motif principal unique, argent dépersonnalisé, fusion du lot 2.
import pandas as pd

from urgence_synth.contrat import COLUMNS, CONTENT_COLUMNS, END_DATE, KEY_COLUMNS, SITES, START_DATE
from urgence_synth.depersonnalisation import depersonalize

QUARANTINE_COLUMNS = ("source_row", "batch_id", "row_version", "quarantine_reason")
INTEGER_COLUMNS = ("source_row", "batch_id", "row_version", "visites_total", "admissions", "civieres_occupees_8h")


def read_bronze_csv(path):
    """Lit un CSV bronze en conservant toutes les valeurs comme texte."""
    frame = pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8")
    assert tuple(frame.columns) == COLUMNS, "Colonnes du bronze différentes du contrat."
    return frame


def quarantine_reasons(bronze):
    """Attribue le premier motif applicable selon l'ordre de priorité, ou une chaîne vide."""
    dates = pd.to_datetime(bronze["visit_date"], format="%Y-%m-%d", errors="coerce")
    visits = pd.to_numeric(bronze["visites_total"], errors="coerce")
    admissions = pd.to_numeric(bronze["admissions"], errors="coerce")
    invalid_date = dates.isna() | (dates < pd.Timestamp(START_DATE)) | (dates > pd.Timestamp(END_DATE))
    unknown_site = ~bronze["site_code"].isin(SITES)
    negative_visits = visits.isna() | (visits < 0)
    admissions_gt_visits = admissions.isna() | (admissions < 0) | (admissions > visits)
    reasons = pd.Series("", index=bronze.index, dtype=object)
    for name, mask in (
        ("admissions_gt_visits", admissions_gt_visits),
        ("negative_visits", negative_visits),
        ("unknown_site", unknown_site),
        ("invalid_date", invalid_date),
    ):
        reasons[mask] = name
    candidates = reasons == ""
    ordered = bronze[candidates].sort_values("source_row", key=lambda values: values.astype(int))
    duplicate_index = ordered.index[ordered.duplicated(list(CONTENT_COLUMNS), keep="first")]
    reasons[duplicate_index] = "exact_duplicate"
    return reasons


def split_quarantine(bronze):
    """Sépare les lignes retenues (typées) de la quarantaine (sans note libre)."""
    reasons = quarantine_reasons(bronze)
    rejected = bronze[reasons != ""].copy()
    rejected["quarantine_reason"] = reasons[reasons != ""]
    quarantine = rejected[list(QUARANTINE_COLUMNS)].copy()
    for name in ("source_row", "batch_id", "row_version"):
        quarantine[name] = quarantine[name].astype("int64")
    retained = bronze[reasons == ""].copy()
    for name in INTEGER_COLUMNS:
        retained[name] = retained[name].astype("int64")
    retained["visit_date"] = pd.to_datetime(retained["visit_date"], format="%Y-%m-%d")
    return retained.reset_index(drop=True), quarantine.reset_index(drop=True)


def to_silver(bronze, salt):
    """Applique la quarantaine puis la dépersonnalisation ; retourne (argent, quarantaine)."""
    retained, quarantine = split_quarantine(bronze)
    silver = depersonalize(retained, salt)
    silver = silver.sort_values(list(KEY_COLUMNS)).reset_index(drop=True)
    return silver, quarantine


def merge_batch(silver, incoming):
    """Fusion au grain (visit_date, site_code) : mise à jour si row_version entrant supérieur, insertion sinon.

    Retourne (argent fusionné, nombre d'insertions, nombre de mises à jour).
    """
    key = list(KEY_COLUMNS)
    assert not incoming.duplicated(key).any(), "Le lot entrant contient des clés dupliquées."
    current = silver.set_index(key)
    arriving = incoming.set_index(key)[current.columns]
    common = arriving.index.intersection(current.index)
    newer = common[arriving.loc[common, "row_version"].to_numpy() > current.loc[common, "row_version"].to_numpy()]
    new_keys = arriving.index.difference(current.index)
    merged = current.copy()
    merged.loc[newer, :] = arriving.loc[newer, :]
    merged = pd.concat([merged, arriving.loc[new_keys]])
    for name in INTEGER_COLUMNS:
        if name in merged.columns:
            merged[name] = merged[name].astype("int64")
    merged = merged.reset_index().sort_values(key).reset_index(drop=True)
    return merged, len(new_keys), len(newer)


def process_batch(silver, bronze_batch, salt):
    """Contrôle, dépersonnalise et fusionne un lot ; retourne (argent, quarantaine, insertions, mises à jour)."""
    incoming, quarantine = to_silver(bronze_batch, salt)
    merged, inserted, updated = merge_batch(silver, incoming)
    return merged, quarantine, inserted, updated
