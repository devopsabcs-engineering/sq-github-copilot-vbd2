# Générateur à graine fixe des lots 1 et 2 ; toutes les valeurs sont fictives.
import math
from pathlib import Path

import numpy as np
import pandas as pd

from urgence_synth.contrat import COLUMNS, CORRECTION_DAYS, DAY_COUNT, DEFECT_COUNTS, LEAK_COUNTS, LOT1_LAST_DAY, LOT2_FIRST_DAY, SEED, SITES, day_to_date

SITE_BASE_VISITS = {"S01": 180, "S02": 125, "S03": 90, "S04": 60}
SITE_ADMISSION_RATE = {"S01": 0.22, "S02": 0.18, "S03": 0.15, "S04": 0.12}
WEEKDAY_FACTOR = (1.15, 1.05, 1.0, 0.98, 1.03, 0.9, 0.86)
OPERATOR_CODES = tuple(f"OP{number:02d}" for number in range(1, 13))
ROUTINE_NOTES = ("", "", "", "RAS", "Saisie complète", "Compte vérifié en fin de quart")
FICTIF_NAMES = ("Bouleau", "Érable", "Mélèze", "Pruche", "Saule", "Tilleul", "Frêne", "Cèdre", "Sapin", "Orme")
INVALID_DATES = (
    "2024-02-30",
    "2025-13-01",
    "2026-03-15",
    "2023-12-31",
    "2024-04-31",
    "31/01/2024",
    "2025-00-10",
    "2026-01-01",
    "2024-06-31",
    "non daté",
)
UNKNOWN_SITES = ("S05", "S07", "S09", "S99", "S00", "S10", "S12", "S5", "X01", "S08")
GENERATED_DIR = Path("data") / "generated"
LOT1_FILE = "bronze_lot1.csv"
LOT2_FILE = "bronze_lot2.csv"


def _daily_measures(rng):
    """Produit les mesures propres de référence pour chaque jour et chaque site."""
    measures = {}
    for day_index in range(1, DAY_COUNT + 1):
        visit_date = day_to_date(day_index)
        season = 1.0 + 0.1 * math.cos(2.0 * math.pi * (visit_date.timetuple().tm_yday - 15) / 365.25)
        for site_code in SITES:
            mean_visits = SITE_BASE_VISITS[site_code] * WEEKDAY_FACTOR[visit_date.weekday()] * season
            visits = max(0, int(round(mean_visits * (1.0 + rng.normal(0.0, 0.06)))))
            admissions = int(rng.binomial(visits, SITE_ADMISSION_RATE[site_code]))
            stretchers = int(rng.poisson(0.08 * visits))
            measures[(day_index, site_code)] = (visits, admissions, stretchers)
    return measures


def _record(day_index, site_code, values, batch_id, row_version, note, operator):
    visits, admissions, stretchers = values
    return {
        "batch_id": str(batch_id),
        "row_version": str(row_version),
        "visit_date": day_to_date(day_index).isoformat(),
        "site_code": site_code,
        "visites_total": str(visits),
        "admissions": str(admissions),
        "civieres_occupees_8h": str(stretchers),
        "note_saisie": note,
        "saisi_par": operator,
    }


def _finalize(records, rng):
    """Mélange les entrées de façon déterministe et attribue le numéro de ligne source."""
    order = rng.permutation(len(records))
    frame = pd.DataFrame([records[position] for position in order])
    frame.insert(0, "source_row", [str(number) for number in range(1, len(frame) + 1)])
    return frame[list(COLUMNS)].reset_index(drop=True)


def generate_batches(seed=SEED):
    """Retourne (lot1, lot2) sous forme de DataFrames de chaînes, comme lus depuis le CSV bronze."""
    rng = np.random.default_rng(seed)
    measures = _daily_measures(rng)

    clean = []
    for day_index in range(1, LOT1_LAST_DAY + 1):
        for site_code in SITES:
            note = ROUTINE_NOTES[int(rng.integers(len(ROUTINE_NOTES)))]
            operator = OPERATOR_CODES[int(rng.integers(len(OPERATOR_CODES)))]
            clean.append(_record(day_index, site_code, measures[(day_index, site_code)], 1, 1, note, operator))

    leak_total = sum(LEAK_COUNTS.values())
    defect_bases = sum(count for reason, count in DEFECT_COUNTS.items())
    picked = rng.choice(len(clean), size=leak_total + defect_bases, replace=False)
    leak_rows = picked[:leak_total]
    base_rows = list(picked[leak_total:])

    for position, row_index in enumerate(leak_rows):
        number = position % 10
        if position < 10:
            clean[row_index]["note_saisie"] = f"Rappel de Fictif {FICTIF_NAMES[number]} au poste"
        elif position < 20:
            clean[row_index]["note_saisie"] = f"Dossier TEST-{100000 + 37 * position:06d} vérifié"
        else:
            clean[row_index]["note_saisie"] = f"Copie transmise à contact{number:02d}@example.org"

    defects = []
    for number in range(DEFECT_COUNTS["invalid_date"]):
        row = dict(clean[base_rows.pop()])
        row["visit_date"] = INVALID_DATES[number]
        defects.append(row)
    for number in range(DEFECT_COUNTS["unknown_site"]):
        row = dict(clean[base_rows.pop()])
        row["site_code"] = UNKNOWN_SITES[number]
        defects.append(row)
    for number in range(DEFECT_COUNTS["negative_visits"]):
        row = dict(clean[base_rows.pop()])
        row["visites_total"] = str(-1 - number)
        defects.append(row)
    for number in range(DEFECT_COUNTS["admissions_gt_visits"]):
        row = dict(clean[base_rows.pop()])
        row["admissions"] = str(int(row["visites_total"]) + 1 + number)
        defects.append(row)
    for _ in range(DEFECT_COUNTS["exact_duplicate"]):
        defects.append(dict(clean[base_rows.pop()]))

    lot1 = _finalize(clean + defects, rng)

    lot2_records = []
    for day_index in range(LOT2_FIRST_DAY, DAY_COUNT + 1):
        for site_code in SITES:
            operator = OPERATOR_CODES[int(rng.integers(len(OPERATOR_CODES)))]
            lot2_records.append(_record(day_index, site_code, measures[(day_index, site_code)], 2, 1, "", operator))
    for day_index in CORRECTION_DAYS:
        for site_code in SITES:
            visits, _, stretchers = measures[(day_index, site_code)]
            corrected_visits = visits + int(rng.integers(3, 16))
            corrected_admissions = int(rng.binomial(corrected_visits, SITE_ADMISSION_RATE[site_code]))
            operator = OPERATOR_CODES[int(rng.integers(len(OPERATOR_CODES)))]
            values = (corrected_visits, corrected_admissions, stretchers)
            lot2_records.append(_record(day_index, site_code, values, 2, 2, "Correction du compte", operator))
    lot2 = _finalize(lot2_records, rng)
    return lot1, lot2


def write_bronze_csv(directory=GENERATED_DIR, seed=SEED):
    """Écrit les deux lots en CSV UTF-8 à fins de ligne LF et retourne leurs chemins."""
    target = Path(directory)
    target.mkdir(parents=True, exist_ok=True)
    lot1, lot2 = generate_batches(seed)
    paths = []
    for frame, name in ((lot1, LOT1_FILE), (lot2, LOT2_FILE)):
        path = target / name
        frame.to_csv(path, index=False, lineterminator="\n", encoding="utf-8")
        paths.append(path)
    return tuple(paths)
