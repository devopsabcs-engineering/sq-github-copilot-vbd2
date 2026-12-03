# Modèles de référence et régression Ridge ; prétraitement ajusté sur l'apprentissage seulement.
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from urgence_synth.variables import CATEGORICAL_FEATURES, FEATURE_COLUMNS, NUMERIC_FEATURES, TARGET_COLUMN, split_temporal

RIDGE_ALPHA = 1.0
EVALUATED_SPLITS = ("validation", "test")


def build_ridge_pipeline(alpha=RIDGE_ALPHA):
    """Pipeline scikit-learn : encodage des catégories, mise à l'échelle des retards, Ridge."""
    preprocessing = ColumnTransformer(
        [
            ("categories", OneHotEncoder(handle_unknown="ignore"), list(CATEGORICAL_FEATURES)),
            ("numeric", StandardScaler(), list(NUMERIC_FEATURES)),
        ]
    )
    return Pipeline([("preprocessing", preprocessing), ("ridge", Ridge(alpha=alpha))])


def baseline_predictions(frame):
    """Prévisions de référence : la veille et le même jour de la semaine précédente."""
    return {"baseline_lag1": frame["lag1"].astype(float), "baseline_lag7": frame["lag7"].astype(float)}


def _metric_rows(method, split, frame, predictions):
    rows = [{"method": method, "split": split, "site_code": "ALL", "rows": len(frame), "mae": mean_absolute_error(frame[TARGET_COLUMN], predictions)}]
    for site_code, part in frame.groupby("site_code"):
        rows.append(
            {
                "method": method,
                "split": split,
                "site_code": site_code,
                "rows": len(part),
                "mae": mean_absolute_error(part[TARGET_COLUMN], pd.Series(predictions, index=frame.index)[part.index]),
            }
        )
    return rows


def evaluate_models(gold, alpha=RIDGE_ALPHA):
    """Ajuste Ridge sur l'apprentissage et retourne (pipeline, MAE globales et par site en validation et en test).

    Les prévisions ne sont pas tronquées à zéro ; la règle est fixée avant l'évaluation.
    """
    splits = split_temporal(gold)
    model = build_ridge_pipeline(alpha)
    train = splits["train"]
    model.fit(train[list(FEATURE_COLUMNS)], train[TARGET_COLUMN])
    rows = []
    for split in EVALUATED_SPLITS:
        frame = splits[split]
        for method, predictions in baseline_predictions(frame).items():
            rows.extend(_metric_rows(method, split, frame, predictions.to_numpy()))
        rows.extend(_metric_rows("ridge", split, frame, model.predict(frame[list(FEATURE_COLUMNS)])))
    metrics = pd.DataFrame(rows)
    metrics["mae"] = metrics["mae"].round(4)
    return model, metrics
