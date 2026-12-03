# Entraîne les références et Ridge sur l'or et journalise les MAE avec MLflow (journalisation explicite).
"""Usage :

    python azureml/src/train.py --local                      # or du point de contrôle f4, MLflow en fichiers locaux
    python azureml/src/train.py --gold <chemin> --output-dir ./outputs   # exécution Azure ML
"""
import argparse
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
# Le paquet n'est pas installé : on l'importe depuis src/, envoyé avec le code du job.
sys.path.insert(0, str(REPO_ROOT / "src"))

import mlflow  # noqa: E402
import pandas as pd  # noqa: E402

from urgence_synth.contrat import GOLD_ROWS  # noqa: E402
from urgence_synth.modeles import RIDGE_ALPHA, evaluate_models  # noqa: E402

DEFAULT_LOCAL_GOLD = REPO_ROOT / "lab" / "solution" / "f4" / "gold_urgence.csv"


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Entraînement Ridge sur l'or de l'atelier 2.")
    parser.add_argument("--gold", type=Path, default=None, help="CSV or ; défaut en local : lab/solution/f4/gold_urgence.csv.")
    parser.add_argument("--alpha", type=float, default=RIDGE_ALPHA)
    parser.add_argument("--output-dir", type=Path, default=Path("outputs"))
    parser.add_argument("--local", action="store_true", help="MLflow en fichiers locaux sous --output-dir/mlruns.")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    gold_path = args.gold or (DEFAULT_LOCAL_GOLD if args.local else None)
    if gold_path is None:
        raise SystemExit("--gold est obligatoire hors du mode --local.")
    gold = pd.read_csv(gold_path, dtype={"site_code": str, "visit_date": str})
    if len(gold) != GOLD_ROWS:
        raise SystemExit(f"Or : {len(gold)} exemples au lieu de {GOLD_ROWS}.")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    if args.local:
        mlflow.set_tracking_uri((args.output_dir / "mlruns").resolve().as_uri())
    mlflow.autolog(disable=True)

    _, metrics = evaluate_models(gold, alpha=args.alpha)
    metrics_path = args.output_dir / "metriques.csv"
    metrics.to_csv(metrics_path, index=False, lineterminator="\n")

    with mlflow.start_run():
        mlflow.log_params({"alpha": args.alpha, "gold_rows": len(gold), "model": "ridge"})
        for row in metrics.itertuples():
            mlflow.log_metric(f"mae_{row.method}_{row.split}_{row.site_code}", float(row.mae))
        mlflow.log_artifact(str(metrics_path))

    overall = metrics[metrics["site_code"] == "ALL"][["method", "split", "mae"]]
    print(overall.to_string(index=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
