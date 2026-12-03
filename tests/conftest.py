# Données partagées par les tests : la chaîne complète est exécutée une seule fois par session.
import pytest

from urgence_synth.pipeline import run_pipeline

TEST_SALT = "sel-de-test-uniquement"


@pytest.fixture(scope="session")
def salt():
    return TEST_SALT


@pytest.fixture(scope="session")
def result(salt):
    return run_pipeline(salt)


@pytest.fixture(scope="session")
def counts(result):
    return result["counts"]
