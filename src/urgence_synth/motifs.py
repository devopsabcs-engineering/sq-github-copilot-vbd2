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
