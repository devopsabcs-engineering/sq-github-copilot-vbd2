# Contrat de données de l'atelier 2 : constantes uniques partagées par le générateur, les tests et les notebooks.
import datetime as dt

SEED = 20261203
GENERATOR_VERSION = "1.0.0"

START_DATE = dt.date(2024, 1, 1)
END_DATE = dt.date(2025, 12, 28)
DAY_COUNT = 728
SITES = ("S01", "S02", "S03", "S04")

COLUMNS = (
    "source_row",
    "batch_id",
    "row_version",
    "visit_date",
    "site_code",
    "visites_total",
    "admissions",
    "civieres_occupees_8h",
    "note_saisie",
    "saisi_par",
)
# Colonnes comparées pour détecter une copie stricte ; source_row est le numéro de ligne du fichier.
CONTENT_COLUMNS = COLUMNS[1:]
KEY_COLUMNS = ("visit_date", "site_code")

LOT1_LAST_DAY = 700
LOT2_FIRST_DAY = 701
CORRECTION_DAYS = (696, 697, 698, 699, 700)

DEFECT_COUNTS = {
    "invalid_date": 10,
    "unknown_site": 10,
    "negative_visits": 10,
    "admissions_gt_visits": 10,
    "exact_duplicate": 20,
}
# Ordre de priorité du motif principal de quarantaine (skill deidentification-qualite).
QUARANTINE_PRIORITY = (
    "invalid_date",
    "unknown_site",
    "negative_visits",
    "admissions_gt_visits",
    "exact_duplicate",
)
LEAK_COUNTS = {"fictif_name": 10, "fake_test_id": 10, "example_email": 10}

LOT1_CLEAN_ROWS = LOT1_LAST_DAY * len(SITES)
LOT1_ROWS = LOT1_CLEAN_ROWS + sum(DEFECT_COUNTS.values())
LOT2_NEW_ROWS = (DAY_COUNT - LOT1_LAST_DAY) * len(SITES)
LOT2_UPDATES = len(CORRECTION_DAYS) * len(SITES)
LOT2_ROWS = LOT2_NEW_ROWS + LOT2_UPDATES
BRONZE_ROWS = LOT1_ROWS + LOT2_ROWS
SILVER_ROWS = DAY_COUNT * len(SITES)
QUARANTINE_ROWS = sum(DEFECT_COUNTS.values())

MAX_LAG = 7
GOLD_ROWS = (DAY_COUNT - MAX_LAG) * len(SITES)
SPLIT_DAYS = {
    "train": (8, 546),
    "validation": (547, 637),
    "test": (638, 728),
}
SPLIT_ROWS = {"train": 2156, "validation": 364, "test": 364}

SALT_ENV_VAR = "URGENCE_PSEUDO_SALT"

BRONZE_TABLE = "bronze_urgence"
QUARANTINE_TABLE = "quarantine_urgence"
SILVER_TABLE = "silver_urgence"
GOLD_TABLE = "gold_urgence"


def day_to_date(day_index):
    """Convertit un numéro de jour du contrat (1 à 728) en date."""
    return START_DATE + dt.timedelta(days=int(day_index) - 1)


def date_to_day(value):
    """Convertit une date de la période en numéro de jour du contrat."""
    return (value - START_DATE).days + 1
