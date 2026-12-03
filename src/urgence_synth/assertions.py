# Assertions de qualité et de dépersonnalisation appelées par les notebooks et par pytest.
import pandas as pd

from urgence_synth.contrat import END_DATE, GOLD_ROWS, KEY_COLUMNS, QUARANTINE_PRIORITY, SILVER_ROWS, SITES, START_DATE
from urgence_synth.motifs import ANY_EMAIL_PATTERN, FORBIDDEN_ID_PATTERN, FREE_TEXT_COLUMN, LEAK_PATTERNS, OPERATOR_COLUMN, PSEUDONYM_PATTERN, text_columns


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
