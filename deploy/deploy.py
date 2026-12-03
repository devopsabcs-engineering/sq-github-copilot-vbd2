# Publie les définitions Fabric d'un dossier dans un workspace avec fabric-cicd ; ne supprime jamais d'élément.
"""À valider en répétition (G11) : exécution réelle contre un workspace de binôme.

Exemple (participant) :

    az login
    python deploy/deploy.py --workspace-id <identifiant du workspace du binôme>

Exemple (démonstration animateur, avec le modèle sémantique) :

    python deploy/deploy.py --workspace-id <identifiant> --repository-directory fabric --inclure-modele-semantique
"""
import argparse
import sys
import uuid
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_REPOSITORY_DIRECTORY = "lab/depart/fabric"
DEFAULT_ENVIRONMENT = "LAB"
BASE_ITEM_TYPES = ["Lakehouse", "Notebook"]


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description="Publication des éléments Fabric avec fabric-cicd.")
    parser.add_argument("--workspace-id", required=True, help="Identifiant (GUID) du workspace cible.")
    parser.add_argument(
        "--repository-directory",
        default=DEFAULT_REPOSITORY_DIRECTORY,
        help="Dossier des définitions : lab/depart/fabric (participants) ou fabric (solution).",
    )
    parser.add_argument("--environment", default=DEFAULT_ENVIRONMENT, help="Clé d'environnement de parameter.yml.")
    parser.add_argument(
        "--inclure-modele-semantique",
        action="store_true",
        help="Ajoute SemanticModel à la portée ; démonstration animateur seulement.",
    )
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        workspace_id = str(uuid.UUID(args.workspace_id))
    except ValueError:
        print("--workspace-id doit être un GUID.", file=sys.stderr)
        return 2
    repository_directory = (REPO_ROOT / args.repository_directory).resolve()
    if not repository_directory.is_dir():
        print(f"Dossier introuvable : {args.repository_directory}", file=sys.stderr)
        return 2

    # Imports tardifs : l'aide et la validation des arguments fonctionnent sans les dépendances.
    from azure.identity import AzureCliCredential
    from fabric_cicd import FabricWorkspace, publish_all_items

    item_types = list(BASE_ITEM_TYPES)
    if args.inclure_modele_semantique:
        item_types.append("SemanticModel")

    workspace = FabricWorkspace(
        workspace_id=workspace_id,
        environment=args.environment,
        repository_directory=str(repository_directory),
        item_type_in_scope=item_types,
        token_credential=AzureCliCredential(),
    )
    publish_all_items(workspace)
    # Jamais unpublish_all_orphan_items : les éléments créés à la main par le binôme restent intacts.
    return 0


if __name__ == "__main__":
    sys.exit(main())
