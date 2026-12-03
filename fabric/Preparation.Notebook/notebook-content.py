# Fabric notebook source

# METADATA ********************

# META {
# META   "kernel_info": {
# META     "name": "jupyter",
# META     "jupyter_kernel_name": "python3.11"
# META   },
# META   "dependencies": {
# META     "lakehouse": {
# META       "default_lakehouse": "00000000-0000-0000-0000-000000000001",
# META       "default_lakehouse_name": "Urgence",
# META       "default_lakehouse_workspace_id": "00000000-0000-0000-0000-000000000002"
# META     }
# META   }
# META }

# MARKDOWN ********************

# # Préparation des données d'urgence (solution)
#
# Bronze, argent et or avec le code du paquet `urgence_synth` incorporé par `scripts/construire_notebooks.py`. Repli de fusion Spark SQL : `ArgentMergeSpark`.
#
# > Ces gestes ne constituent pas une anonymisation au sens du Règlement sur l'anonymisation des renseignements personnels (RLRQ, chapitre A-2.1, r. 0.1), qui exige notamment une analyse des risques de réidentification et la supervision d'une personne compétente. Le lab applique une dépersonnalisation pédagogique sur des données fictives.
#
# À valider en répétition (G11) : métadonnées et exécution dans Fabric.

# CELL ********************

# Paramètres : valeurs fournies à l'exécution ; le sel n'a jamais de valeur par défaut.
pseudo_salt = ""
files_root = "/lakehouse/default/Files/urgence"
tables_root = "/lakehouse/default/Tables"
write_tables = True

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python",
# META   "tags": [
# META     "parameters"
# META   ]
# META }

# CELL ********************

# Module incorporé : urgence_synth/contrat.py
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

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# CELL ********************

# Module incorporé : urgence_synth/motifs.py
# Catalogue des motifs fictifs de la skill deidentification-qualite ; sert au profilage et aux tests.
import re

import pandas as pd

LEAK_PATTERNS = {
    "fictif_name": r"\bFictif\s+\w+",
    "fake_test_id": r"TEST-\d{6}",
    "example_email": r"[\w.+-]+@example\.org",
}
ANY_EMAIL_PATTERN = r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"
FORBIDDEN_ID_PATTERN = r"\b[A-Za-z]{4}\d{8}\b"
PSEUDONYM_PATTERN = r"^[0-9a-f]{64}$"
FREE_TEXT_COLUMN = "note_saisie"
OPERATOR_COLUMN = "saisi_par"


def count_leaks(frame, column=FREE_TEXT_COLUMN):
    """Compte les lignes qui contiennent chaque motif du catalogue ; sert au profilage, pas à la protection."""
    text = frame[column].fillna("").astype(str)
    counts = {code: int(text.str.contains(pattern, regex=True).sum()) for code, pattern in LEAK_PATTERNS.items()}
    combined = "|".join(f"(?:{pattern})" for pattern in LEAK_PATTERNS.values())
    counts["rows_with_leak"] = int(text.str.contains(combined, regex=True).sum())
    return counts


def find_forbidden_ids(text):
    """Retourne les occurrences du motif interdit de 4 lettres suivies de 8 chiffres."""
    return re.findall(FORBIDDEN_ID_PATTERN, text)


def text_columns(frame):
    """Liste les colonnes textuelles d'un DataFrame."""
    return [name for name in frame.columns if pd.api.types.is_object_dtype(frame[name]) or pd.api.types.is_string_dtype(frame[name])]

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# CELL ********************

# Module incorporé : urgence_synth/depersonnalisation.py
# Suppression de la note libre et pseudonymisation HMAC-SHA256 du code opérateur.
import hashlib
import hmac
import os



def resolve_salt(value=None):
    """Retourne le sel fourni à l'exécution ; échoue s'il est absent, sans valeur par défaut."""
    salt = value if value else os.environ.get(SALT_ENV_VAR, "")
    if not salt or not str(salt).strip():
        raise ValueError(
            f"Sel de pseudonymisation absent : fournir le paramètre d'exécution ou la variable {SALT_ENV_VAR}."
        )
    return str(salt)


def pseudonymize(values, salt):
    """Remplace chaque valeur par son empreinte HMAC-SHA256 hexadécimale."""
    key = resolve_salt(salt).encode("utf-8")
    return values.astype(str).map(lambda item: hmac.new(key, item.encode("utf-8"), hashlib.sha256).hexdigest())


def depersonalize(frame, salt):
    """Supprime la note libre et pseudonymise le code opérateur."""
    result = frame.drop(columns=[FREE_TEXT_COLUMN])
    result[OPERATOR_COLUMN] = pseudonymize(result[OPERATOR_COLUMN], salt)
    return result

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# CELL ********************

# Module incorporé : urgence_synth/assertions.py
# Assertions de qualité et de dépersonnalisation appelées par les notebooks et par pytest.
import pandas as pd



def assert_no_free_text(frame):
    """La colonne de note libre doit avoir été supprimée."""
    assert FREE_TEXT_COLUMN not in frame.columns, "La colonne note_saisie est encore présente."


def assert_no_sensitive_values(frame):
    """Aucun motif du catalogue, aucun courriel ni motif interdit dans les colonnes textuelles."""
    for name in text_columns(frame):
        text = frame[name].fillna("").astype(str)
        for code, pattern in LEAK_PATTERNS.items():
            hits = int(text.str.contains(pattern, regex=True).sum())
            assert hits == 0, f"Motif {code} trouvé {hits} fois dans la colonne {name}."
        emails = int(text.str.contains(ANY_EMAIL_PATTERN, regex=True).sum())
        assert emails == 0, f"Courriel trouvé {emails} fois dans la colonne {name}."
        forbidden = int(text.str.contains(FORBIDDEN_ID_PATTERN, regex=True).sum())
        assert forbidden == 0, f"Motif interdit trouvé {forbidden} fois dans la colonne {name}."


def assert_domain_rules(frame):
    """Dates de la période, sites connus, comptes positifs, admissions bornées et grain unique."""
    dates = pd.to_datetime(frame["visit_date"], format="%Y-%m-%d", errors="coerce")
    assert dates.notna().all(), "Date de visite invalide."
    assert dates.min() >= pd.Timestamp(START_DATE) and dates.max() <= pd.Timestamp(END_DATE), "Date hors de la période du contrat."
    assert frame["site_code"].isin(SITES).all(), "Code de site inconnu."
    visits = pd.to_numeric(frame["visites_total"], errors="coerce")
    admissions = pd.to_numeric(frame["admissions"], errors="coerce")
    stretchers = pd.to_numeric(frame["civieres_occupees_8h"], errors="coerce")
    assert visits.notna().all() and (visits >= 0).all(), "visites_total négatif ou non numérique."
    assert admissions.notna().all() and (admissions >= 0).all(), "admissions négatif ou non numérique."
    assert (admissions <= visits).all(), "admissions supérieur à visites_total."
    assert stretchers.notna().all() and (stretchers >= 0).all(), "civieres_occupees_8h négatif ou non numérique."
    keys = pd.DataFrame({"visit_date": dates, "site_code": frame["site_code"]})
    assert not keys.duplicated(list(KEY_COLUMNS)).any(), "Grain (visit_date, site_code) dupliqué."


def assert_pseudonymized(frame):
    """saisi_par doit être une empreinte HMAC-SHA256 hexadécimale."""
    assert OPERATOR_COLUMN in frame.columns, "La colonne saisi_par est absente."
    valid = frame[OPERATOR_COLUMN].astype(str).str.match(PSEUDONYM_PATTERN)
    assert valid.all(), "saisi_par n'est pas pseudonymisé."


def assert_silver_layer(frame, expected_rows=None):
    """Contrôles complets de l'argent ; échouent volontairement sur le bronze."""
    assert_no_free_text(frame)
    assert_no_sensitive_values(frame)
    assert_domain_rules(frame)
    assert_pseudonymized(frame)
    if expected_rows is not None:
        assert len(frame) == expected_rows, f"Argent : {len(frame)} lignes au lieu de {expected_rows}."


def assert_quarantine_layer(frame, expected_rows=None):
    """Un seul motif principal connu par ligne et aucune note libre."""
    assert_no_free_text(frame)
    assert frame["quarantine_reason"].isin(QUARANTINE_PRIORITY).all(), "Motif de quarantaine inconnu."
    assert not frame.duplicated(["batch_id", "source_row"]).any(), "Ligne source mise en quarantaine deux fois."
    if expected_rows is not None:
        assert len(frame) == expected_rows, f"Quarantaine : {len(frame)} lignes au lieu de {expected_rows}."


def assert_gold_layer(frame, expected_rows=GOLD_ROWS):
    """Or complet, sans valeur manquante, sans note libre ni motif sensible."""
    assert_no_free_text(frame)
    assert_no_sensitive_values(frame)
    assert OPERATOR_COLUMN not in frame.columns, "L'or ne doit pas contenir saisi_par."
    features = ["lag1", "lag7", "mean_7d", "weekday", "target"]
    assert frame[features].notna().all().all(), "Valeur manquante dans l'or."
    assert len(frame) == expected_rows, f"Or : {len(frame)} exemples au lieu de {expected_rows}."


def assert_silver_complete(frame):
    """Argent final : 728 jours pour chacun des 4 sites."""
    assert_silver_layer(frame, expected_rows=SILVER_ROWS)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# CELL ********************

# Module incorporé : urgence_synth/medaillon.py
# Médaillon : bronze brut, quarantaine à motif principal unique, argent dépersonnalisé, fusion du lot 2.
import pandas as pd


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

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# CELL ********************

# Module incorporé : urgence_synth/variables.py
# Variables de l'or calculées avec l'information disponible à la fin du jour d-1, et découpage temporel.
import pandas as pd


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

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# CELL ********************

# Bronze : lecture brute et profilage des motifs.
bronze_lot1 = read_bronze_csv(f"{files_root}/bronze_lot1.csv")
bronze_lot2 = read_bronze_csv(f"{files_root}/bronze_lot2.csv")
assert (len(bronze_lot1), len(bronze_lot2)) == (LOT1_ROWS, LOT2_ROWS)
print(count_leaks(bronze_lot1))

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# CELL ********************

# Argent du lot 1 : quarantaine puis dépersonnalisation ; échoue si le sel est absent.
salt = resolve_salt(pseudo_salt)
silver_lot1, quarantine_lot1 = to_silver(bronze_lot1, salt)
assert_silver_layer(silver_lot1, expected_rows=LOT1_CLEAN_ROWS)
assert_quarantine_layer(quarantine_lot1, expected_rows=QUARANTINE_ROWS)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# CELL ********************

# Fusion du lot 2 puis rejeu sans effet.
silver, quarantine_lot2, inserted, updated = process_batch(silver_lot1, bronze_lot2, salt)
assert (inserted, updated) == (LOT2_NEW_ROWS, LOT2_UPDATES), (inserted, updated)
assert len(quarantine_lot2) == 0
_, _, replay_inserted, replay_updated = process_batch(silver, bronze_lot2, salt)
assert (replay_inserted, replay_updated) == (0, 0)
assert_silver_complete(silver)
quarantine = pd.concat([quarantine_lot1, quarantine_lot2], ignore_index=True)

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# CELL ********************

# Or et découpage temporel.
gold = build_gold(silver)
assert_gold_layer(gold)
split_rows = {name: len(frame) for name, frame in split_temporal(gold).items()}
assert split_rows == SPLIT_ROWS, split_rows

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }

# CELL ********************

# Écriture Delta avec deltalake ; la fusion est faite en pandas (DR-03). À valider en répétition (G11).
if write_tables:
    from deltalake import write_deltalake

    silver_out = silver.assign(visit_date=silver["visit_date"].dt.date)
    for table_name, frame in (
        (QUARANTINE_TABLE, quarantine),
        (SILVER_TABLE, silver_out),
        (GOLD_TABLE, gold),
    ):
        write_deltalake(f"{tables_root}/{table_name}", frame, mode="overwrite")

# METADATA ********************

# META {
# META   "language": "python",
# META   "language_group": "jupyter_python"
# META }
