# Suppression de la note libre et pseudonymisation HMAC-SHA256 du code opérateur.
import hashlib
import hmac
import os

from urgence_synth.contrat import SALT_ENV_VAR
from urgence_synth.motifs import FREE_TEXT_COLUMN, OPERATOR_COLUMN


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
