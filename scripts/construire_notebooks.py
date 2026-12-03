# Génère les notebooks Fabric (départ et solution), les points de contrôle CSV et data/provenance.md.
"""Usage :

    python scripts/construire_notebooks.py                       # régénère les deux notebooks
    python scripts/construire_notebooks.py --verifier            # échoue si un notebook n'est pas à jour
    python scripts/construire_notebooks.py --points-de-controle  # CSV de points de contrôle et provenance

Le sel de pseudonymisation des points de contrôle argent est lu dans --sel ou dans la variable
URGENCE_PSEUDO_SALT ; il n'est jamais écrit dans un fichier.
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

PACKAGE_DIR = REPO_ROOT / "src" / "urgence_synth"
STARTER_NOTEBOOK = REPO_ROOT / "lab" / "depart" / "fabric" / "Preparation.Notebook" / "notebook-content.py"
SOLUTION_NOTEBOOK = REPO_ROOT / "fabric" / "Preparation.Notebook" / "notebook-content.py"
CHECKPOINT_DIR = REPO_ROOT / "lab" / "solution"
PROVENANCE_FILE = REPO_ROOT / "data" / "provenance.md"

STARTER_MODULES = ("contrat", "motifs", "assertions")
SOLUTION_MODULES = ("contrat", "motifs", "depersonnalisation", "assertions", "medaillon", "variables")
EMBED_MARKER = "# Module incorporé : urgence_synth/{name}.py"
TEST_CELL_MARKER = "# Cellule de test"
PARAMETERS_MARKER = "# Paramètres"
# Identifiants fictifs remplacés au déploiement par fabric/parameter.yml (find_replace).
LAKEHOUSE_ID_PLACEHOLDER = "00000000-0000-0000-0000-000000000001"
WORKSPACE_ID_PLACEHOLDER = "00000000-0000-0000-0000-000000000002"
LAKEHOUSE_NAME = "Urgence"

CELL_HEADER = "# CELL ********************"
MARKDOWN_HEADER = "# MARKDOWN ********************"
METADATA_HEADER = "# METADATA ********************"

REGULATORY_MESSAGE = (
    "> Ces gestes ne constituent pas une anonymisation au sens du Règlement sur l'anonymisation des "
    "renseignements personnels (RLRQ, chapitre A-2.1, r. 0.1), qui exige notamment une analyse des risques "
    "de réidentification et la supervision d'une personne compétente. Le lab applique une dépersonnalisation "
    "pédagogique sur des données fictives."
)

PARAMETERS_CELL = f"""{PARAMETERS_MARKER} : valeurs fournies à l'exécution ; le sel n'a jamais de valeur par défaut.
pseudo_salt = ""
files_root = "/lakehouse/default/Files/urgence"
tables_root = "/lakehouse/default/Tables"
write_tables = True"""

CHECKPOINTS = {
    "f1": ("bronze_lot1.csv", "bronze_lot2.csv"),
    "f2": ("silver_lot1.csv", "quarantine_lot1.csv"),
    "f3": ("silver_urgence.csv", "quarantine_urgence.csv"),
    "f4": ("gold_urgence.csv",),
    "f5": ("metriques.csv",),
}


def embed_module(name):
    """Retourne le code d'un module du paquet sans ses imports internes, précédé du marqueur."""
    source = (PACKAGE_DIR / f"{name}.py").read_text(encoding="utf-8")
    lines = [line for line in source.splitlines() if not line.startswith(("from urgence_synth", "import urgence_synth"))]
    return EMBED_MARKER.format(name=name) + "\n" + "\n".join(lines).strip("\n")


def _meta_block(payload):
    text = json.dumps(payload, indent=2, ensure_ascii=False)
    return "\n".join(f"# META {line}" if line else "# META" for line in text.splitlines())


def render_notebook(cells):
    """Produit le format source Git d'un notebook Python Fabric. À valider en répétition (G11)."""
    header = {
        "kernel_info": {"name": "jupyter", "jupyter_kernel_name": "python3.11"},
        "dependencies": {
            "lakehouse": {
                "default_lakehouse": LAKEHOUSE_ID_PLACEHOLDER,
                "default_lakehouse_name": LAKEHOUSE_NAME,
                "default_lakehouse_workspace_id": WORKSPACE_ID_PLACEHOLDER,
            }
        },
    }
    parts = ["# Fabric notebook source", "", METADATA_HEADER, "", _meta_block(header)]
    for kind, text in cells:
        if kind == "markdown":
            parts += ["", MARKDOWN_HEADER, ""]
            parts += [f"# {line}" if line else "#" for line in text.splitlines()]
        else:
            meta = {"language": "python", "language_group": "jupyter_python"}
            if text.startswith(PARAMETERS_MARKER):
                meta["tags"] = ["parameters"]
            parts += ["", CELL_HEADER, "", text, "", METADATA_HEADER, "", _meta_block(meta)]
    return "\n".join(parts) + "\n"


def parse_notebook(text):
    """Retourne la liste des cellules de code d'un notebook généré, dans l'ordre."""
    cells = []
    for chunk in text.split(CELL_HEADER)[1:]:
        code = chunk.split(METADATA_HEADER)[0]
        cells.append(code.strip("\n"))
    return cells


def _intro(title, body):
    return "\n".join([f"# {title}", "", body, "", REGULATORY_MESSAGE, "", "À valider en répétition (G11) : métadonnées et exécution dans Fabric."])


def starter_cells():
    cells = [
        ("markdown", _intro(
            "Préparation des données d'urgence (départ)",
            "Complétez les cellules marquées `# À COMPLÉTER` avec l'agent notebook. Les cellules de test fournies "
            "échouent tant que la couche reste égale au bronze.",
        )),
        ("code", PARAMETERS_CELL),
        ("markdown", "## Cellules fournies\n\nContrat, motifs et assertions : ne pas modifier."),
    ]
    cells += [("code", embed_module(name)) for name in STARTER_MODULES]
    cells += [
        ("markdown", "## Bronze"),
        ("code", "# Lecture brute : toutes les valeurs restent du texte.\n"
                 "bronze_lot1 = pd.read_csv(f\"{files_root}/bronze_lot1.csv\", dtype=str, keep_default_na=False)\n"
                 "bronze_lot2 = pd.read_csv(f\"{files_root}/bronze_lot2.csv\", dtype=str, keep_default_na=False)\n"
                 "print(len(bronze_lot1), len(bronze_lot2))"),
        ("markdown", "## F2 : profilage, quarantaine et dépersonnalisation"),
        ("code", "# À COMPLÉTER (F2) : compter les motifs de LEAK_PATTERNS dans note_saisie.\nleak_counts = {}"),
        ("code", "# À COMPLÉTER (F2) : quarantaine à motif principal unique, suppression de note_saisie,\n"
                 "# pseudonymisation HMAC-SHA256 de saisi_par avec pseudo_salt.\n"
                 "silver_lot1 = bronze_lot1.copy()\n"
                 "quarantine_lot1 = bronze_lot1.assign(quarantine_reason=\"\")"),
        ("code", f"{TEST_CELL_MARKER} F2 : échoue sur le bronze.\n"
                 "assert_silver_layer(silver_lot1, expected_rows=LOT1_CLEAN_ROWS)\n"
                 "assert_quarantine_layer(quarantine_lot1, expected_rows=QUARANTINE_ROWS)"),
        ("markdown", "## F3 : fusion du lot 2"),
        ("code", "# À COMPLÉTER (F3) : fusion au grain (visit_date, site_code) conditionnée sur row_version.\n"
                 "silver = silver_lot1.copy()\n"
                 "inserted, updated = 0, 0"),
        ("code", f"{TEST_CELL_MARKER} F3 : 112 insertions, 20 mises à jour, argent complet.\n"
                 "assert (inserted, updated) == (LOT2_NEW_ROWS, LOT2_UPDATES), (inserted, updated)\n"
                 "assert_silver_complete(silver)"),
        ("markdown", "## F4 : or"),
        ("code", "# À COMPLÉTER (F4) : lag1, lag7, moyenne d-7 à d-1 après décalage, jour de semaine, site.\n"
                 "gold = silver.copy()"),
        ("code", f"{TEST_CELL_MARKER} F4 : 2 884 exemples sans valeur manquante.\nassert_gold_layer(gold)"),
    ]
    return cells


def solution_cells():
    cells = [
        ("markdown", _intro(
            "Préparation des données d'urgence (solution)",
            "Bronze, argent et or avec le code du paquet `urgence_synth` incorporé par "
            "`scripts/construire_notebooks.py`. Repli de fusion Spark SQL : `ArgentMergeSpark`.",
        )),
        ("code", PARAMETERS_CELL),
    ]
    cells += [("code", embed_module(name)) for name in SOLUTION_MODULES]
    cells += [
        ("code", "# Bronze : lecture brute et profilage des motifs.\n"
                 "bronze_lot1 = read_bronze_csv(f\"{files_root}/bronze_lot1.csv\")\n"
                 "bronze_lot2 = read_bronze_csv(f\"{files_root}/bronze_lot2.csv\")\n"
                 "assert (len(bronze_lot1), len(bronze_lot2)) == (LOT1_ROWS, LOT2_ROWS)\n"
                 "print(count_leaks(bronze_lot1))"),
        ("code", "# Argent du lot 1 : quarantaine puis dépersonnalisation ; échoue si le sel est absent.\n"
                 "salt = resolve_salt(pseudo_salt)\n"
                 "silver_lot1, quarantine_lot1 = to_silver(bronze_lot1, salt)\n"
                 "assert_silver_layer(silver_lot1, expected_rows=LOT1_CLEAN_ROWS)\n"
                 "assert_quarantine_layer(quarantine_lot1, expected_rows=QUARANTINE_ROWS)"),
        ("code", "# Fusion du lot 2 puis rejeu sans effet.\n"
                 "silver, quarantine_lot2, inserted, updated = process_batch(silver_lot1, bronze_lot2, salt)\n"
                 "assert (inserted, updated) == (LOT2_NEW_ROWS, LOT2_UPDATES), (inserted, updated)\n"
                 "assert len(quarantine_lot2) == 0\n"
                 "_, _, replay_inserted, replay_updated = process_batch(silver, bronze_lot2, salt)\n"
                 "assert (replay_inserted, replay_updated) == (0, 0)\n"
                 "assert_silver_complete(silver)\n"
                 "quarantine = pd.concat([quarantine_lot1, quarantine_lot2], ignore_index=True)"),
        ("code", "# Or et découpage temporel.\n"
                 "gold = build_gold(silver)\n"
                 "assert_gold_layer(gold)\n"
                 "split_rows = {name: len(frame) for name, frame in split_temporal(gold).items()}\n"
                 "assert split_rows == SPLIT_ROWS, split_rows"),
        ("code", "# Écriture Delta avec deltalake ; la fusion est faite en pandas (DR-03). À valider en répétition (G11).\n"
                 "if write_tables:\n"
                 "    from deltalake import write_deltalake\n"
                 "\n"
                 "    silver_out = silver.assign(visit_date=silver[\"visit_date\"].dt.date)\n"
                 "    for table_name, frame in (\n"
                 "        (QUARANTINE_TABLE, quarantine),\n"
                 "        (SILVER_TABLE, silver_out),\n"
                 "        (GOLD_TABLE, gold),\n"
                 "    ):\n"
                 "        write_deltalake(f\"{tables_root}/{table_name}\", frame, mode=\"overwrite\")"),
    ]
    return cells


def notebook_targets():
    return {STARTER_NOTEBOOK: render_notebook(starter_cells()), SOLUTION_NOTEBOOK: render_notebook(solution_cells())}


def write_notebooks(check=False):
    """Écrit les notebooks ; en mode vérification, retourne ceux qui ne sont pas à jour."""
    outdated = []
    for path, content in notebook_targets().items():
        current = path.read_text(encoding="utf-8") if path.exists() else None
        if current != content:
            outdated.append(path)
            if not check:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(content, encoding="utf-8", newline="\n")
    return outdated


def _sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _write_csv(frame, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False, lineterminator="\n", encoding="utf-8")
    return path


def build_checkpoints(salt):
    """Écrit les CSV de points de contrôle et data/provenance.md ; retourne les comptes observés."""
    from urgence_synth.contrat import GENERATOR_VERSION, SEED
    from urgence_synth.generation import write_bronze_csv
    from urgence_synth.modeles import evaluate_models
    from urgence_synth.pipeline import run_pipeline

    result = run_pipeline(salt)
    generated = write_bronze_csv(REPO_ROOT / "data" / "generated")
    _, metrics = evaluate_models(result["gold"])
    quarantine_lot1 = result["quarantine"][result["quarantine"]["batch_id"] == 1]

    def dated(frame):
        return frame.assign(visit_date=frame["visit_date"].dt.strftime("%Y-%m-%d"))

    frames = {
        "f1": (result["lot1"], result["lot2"]),
        "f2": (dated(result["silver_lot1"]), quarantine_lot1),
        "f3": (dated(result["silver"]), result["quarantine"]),
        "f4": (result["gold"],),
        "f5": (metrics,),
    }
    written = []
    for folder, names in CHECKPOINTS.items():
        for name, frame in zip(names, frames[folder]):
            written.append(_write_csv(frame, CHECKPOINT_DIR / folder / name))
    PROVENANCE_FILE.write_text(
        _provenance(result["counts"], metrics, generated, written, SEED, GENERATOR_VERSION), encoding="utf-8", newline="\n"
    )
    return result["counts"], metrics


def _provenance(counts, metrics, generated, written, seed, version):
    def rel(path):
        return path.relative_to(REPO_ROOT).as_posix()

    lines = [
        "# Provenance des données générées",
        "",
        "Toutes les valeurs sont générées ; aucun enregistrement réel n'est utilisé. Fichier produit par "
        "`python scripts/construire_notebooks.py --points-de-controle` ; ne pas modifier à la main.",
        "",
        "## Générateur",
        "",
        f"* Graine : `{seed}`.",
        "* Algorithme : `numpy.random.default_rng` (PCG64), paquet `urgence_synth.generation`.",
        f"* Version du générateur : `{version}`.",
        "* Sel de pseudonymisation des points de contrôle argent : fourni à l'exécution, jamais consigné.",
        "",
        "## Empreintes SHA-256",
        "",
        "| Fichier | SHA-256 |",
        "| --- | --- |",
    ]
    lines += [f"| `{rel(path)}` | `{_sha256(path)}` |" for path in (*generated, *written)]
    lines += [
        "",
        "Les fichiers de `data/generated/` ne sont pas versionnés ; leur empreinte égale celle de `lab/solution/f1/`.",
        "",
        "## Comptes observés localement",
        "",
        "| Élément | Compte |",
        "| --- | --- |",
        f"| Bronze lot 1 | {counts['bronze_lot1']} |",
        f"| Bronze lot 2 | {counts['bronze_lot2']} |",
        f"| Bronze total | {counts['bronze_total']} |",
        f"| Lignes avec fuite en bronze | {counts['leaks']['rows_with_leak']} |",
        f"| Argent après lot 1 | {counts['silver_lot1']} |",
        f"| Quarantaine | {counts['quarantine']} |",
        f"| Insertions du lot 2 | {counts['lot2_inserted']} |",
        f"| Mises à jour du lot 2 | {counts['lot2_updated']} |",
        f"| Rejeu du lot 2 (insertions, mises à jour) | {counts['replay_inserted']}, {counts['replay_updated']} |",
        f"| Argent final | {counts['silver']} |",
        f"| Or | {counts['gold']} |",
        f"| Apprentissage, validation, test | {counts['splits']['train']}, {counts['splits']['validation']}, {counts['splits']['test']} |",
        "",
        "Comptes observés localement avec pytest, pas encore dans Fabric (À valider en répétition (G11)).",
        "",
        "## MAE observées localement",
        "",
        "| Méthode | Ensemble | MAE |",
        "| --- | --- | --- |",
    ]
    overall = metrics[metrics["site_code"] == "ALL"]
    lines += [f"| {row.method} | {row.split} | {row.mae:.4f} |" for row in overall.itertuples()]
    return "\n".join(lines) + "\n"


def main(argv=None):
    parser = argparse.ArgumentParser(description="Génère les notebooks Fabric et les points de contrôle.")
    parser.add_argument("--verifier", action="store_true", help="Échoue si un notebook généré n'est pas à jour.")
    parser.add_argument("--points-de-controle", action="store_true", help="Écrit les CSV de points de contrôle et la provenance.")
    parser.add_argument("--sel", default=None, help="Sel de pseudonymisation ; sinon URGENCE_PSEUDO_SALT.")
    args = parser.parse_args(argv)

    outdated = write_notebooks(check=args.verifier)
    if args.verifier and outdated:
        print("Notebooks à régénérer : " + ", ".join(path.relative_to(REPO_ROOT).as_posix() for path in outdated))
        return 1
    if args.points_de_controle:
        from urgence_synth.depersonnalisation import resolve_salt

        counts, _ = build_checkpoints(resolve_salt(args.sel))
        print(json.dumps({key: value for key, value in counts.items() if key != "quarantine_by_reason"}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
