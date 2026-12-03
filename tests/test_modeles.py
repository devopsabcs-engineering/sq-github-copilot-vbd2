# Modèles : références et Ridge évalués sur la validation et le test, globalement et par site.
import math

import pytest

from urgence_synth.modeles import evaluate_models


@pytest.fixture(scope="module")
def metrics(result):
    _, frame = evaluate_models(result["gold"])
    return frame


def test_structure_des_metriques(metrics):
    assert set(metrics["method"]) == {"baseline_lag1", "baseline_lag7", "ridge"}
    assert set(metrics["split"]) == {"validation", "test"}
    assert set(metrics["site_code"]) == {"ALL", "S01", "S02", "S03", "S04"}
    assert len(metrics) == 3 * 2 * 5
    overall = metrics[metrics["site_code"] == "ALL"]
    assert set(overall["rows"]) == {364}
    assert all(math.isfinite(value) and value > 0 for value in metrics["mae"])


def test_ridge_meilleur_que_la_veille(metrics):
    overall = metrics[metrics["site_code"] == "ALL"].set_index(["split", "method"])["mae"]
    for split in ("validation", "test"):
        assert overall[(split, "ridge")] < overall[(split, "baseline_lag1")]


def test_resultats_deterministes(result, metrics):
    _, again = evaluate_models(result["gold"])
    assert again.equals(metrics)
