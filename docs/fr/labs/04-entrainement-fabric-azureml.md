---
title: "Lab F4 : entraînement dans Fabric et Azure ML"
description: Entraîner deux modèles de référence et un pipeline Ridge sur l'or avec un découpage temporel, journaliser l'expérience avec MLflow, soumettre le même script en job Azure ML et comparer les MAE
ms.date: 2026-12-03
ms.topic: tutorial
keywords:
  - mlflow
  - ridge
  - azure machine learning
  - mae
estimated_reading_time: 12
---

## En bref

* Durée : 55 minutes, soit 20 dans Fabric, 30 dans Azure ML et 5 de comparaison
* Créneau : 14:35-15:30, après une démonstration de 5 minutes
* Objectif : le participant sait évaluer un modèle classique sur une fenêtre future, le comparer à des modèles de référence, journaliser explicitement une expérience MLflow et soumettre le même entraînement en command job Azure ML.

## Prérequis

* Lab F3 terminé : table `gold_urgence` de 2 884 exemples dans le Lakehouse.
* Workspace Azure ML de l'atelier, data asset partagé `gold_urgence:1` enregistré d'avance et environnement figé dans `azureml/job.yml` (G7).
* Azure CLI et extension `ml` installées ; nom du groupe de ressources et de l'espace Azure ML transmis par l'animation.

## Permissions

* Fabric : rôle Contributor sur le workspace du binôme.
* Azure ML : rôle AzureML Data Scientist sur l'espace de travail de l'atelier ; le job s'exécute avec l'identité de l'utilisateur.
* Aucun point de terminaison, registre de modèles ni déploiement n'est autorisé.

## Coûts

* Une session de notebook Python dans Fabric.
* Un calcul serverless `Standard_DS3_v2` le temps du job, soit quelques minutes par binôme. Montant exact à confirmer avec la calculatrice de prix, en dollars canadiens.

## Étapes

### Fabric : références, Ridge et MLflow (20 minutes)

1. Dans Copilot Chat, lancez l'invite `.github/prompts/f4-entrainement.prompt.md` avec la commande `/f4-entrainement`. Elle ajoute une section d'entraînement à la fin du notebook `Preparation` et vérifie la cohérence avec `azureml/src/train.py`.
2. Relisez les cellules proposées : lecture de l'or seulement, découpage temporel sans mélange, prétraitement ajusté sur l'apprentissage seulement, `mlflow.autolog(disable=True)`, aucune donnée journalisée comme artefact.
3. Exécutez la section. Elle calcule la MAE des deux références (`baseline_lag1`, `baseline_lag7`) et de `ridge`, globalement et par site, en validation puis en test.
4. Ouvrez l'expérience MLflow dans le workspace et vérifiez les paramètres, les métriques et l'empreinte de l'entrée.
5. Localement, installez les dépendances figées du script, exécutez-le en mode fichiers et comparez le résultat au point de contrôle. La comparaison ne doit afficher aucune différence.

    ```powershell
    python -m pip install -r azureml/requirements.txt
    python azureml/src/train.py --local --output-dir outputs
    Compare-Object (Get-Content outputs/metriques.csv) (Get-Content lab/solution/f5/metriques.csv)
    python -m pytest tests/test_modeles.py -q
    ```

### Azure ML : command job serverless (30 minutes)

1. Ouvrez `azureml/job.yml` et repérez l'entrée `azureml:gold_urgence:1`, l'environnement à version explicite, l'absence de `compute` et l'identité `user_identity`. Ne modifiez pas ce fichier.
2. Soumettez le job au plus tard à 14:55 et notez son nom dans votre fiche de suivi.

    ```powershell
    az ml job create --file azureml/job.yml --resource-group <groupe-de-ressources> --workspace-name <espace-azure-ml> --query name -o tsv
    ```

3. Suivez son état.

    ```powershell
    az ml job show --name <nom-du-job> --resource-group <groupe-de-ressources> --workspace-name <espace-azure-ml> --query status -o tsv
    ```

4. Si le job n'est pas à l'état Running 10 minutes après la soumission, basculez : examinez l'exécution préparée par l'animation, étiquetée « préexécutée ». L'objectif « job Azure ML soumis et terminé » est alors non validé.
5. Quand le job est Completed, ouvrez ses métriques dans le studio Azure ML.

### Comparaison (5 minutes)

1. Comparez les MAE globales de validation et de test obtenues dans Fabric, en local et dans Azure ML. Tolérance annoncée : 0,001 visite, puisque le script, les données et le découpage sont identiques.
2. Consignez dans votre fiche : MAE de chaque méthode, modèle retenu sur la validation et MAE de test évaluée une seule fois.

!!! success "Résultat attendu"

    Expérience MLflow journalisée dans Fabric ; `Compare-Object` sans différence ; job Azure ML à l'état Completed ; MAE identiques à la tolérance près. Valeurs observées localement en validation : 12,2005 pour `baseline_lag1`, 7,2060 pour `baseline_lag7` et 5,9513 pour `ridge`. Aucune amélioration n'est garantie : un modèle moins bon que les références reste un résultat pédagogique valable.

!!! note "À valider en répétition (G11)"

    La présence de scikit-learn et de MLflow dans le notebook Python Fabric, la journalisation dans l'expérience du workspace, la soumission avec la version figée de l'environnement (G7), le quota serverless de 9 fois les vCPU retenus et la tolérance de 0,001 restent à confirmer.

## Contrôle négatif

1. Lancez le script d'entraînement hors du mode local et sans entrée.

    ```powershell
    python azureml/src/train.py
    ```

2. Le script doit s'arrêter avec le message « --gold est obligatoire hors du mode --local. » sans rien entraîner.
3. Variante : passez l'argent final au lieu de l'or avec `--gold lab/solution/f3/silver_urgence.csv`. Le script doit refuser l'entrée, car elle ne compte pas 2 884 exemples.

## Dépannage

| Symptôme                                   | Remède                                                                                        |
|--------------------------------------------|-----------------------------------------------------------------------------------------------|
| `ModuleNotFoundError: sklearn` dans Fabric | Prévenir l'animation ; aucun item Environment, installation `%pip` seulement en extension     |
| Métriques MLflow absentes                  | Vérifier que l'exécution est ouverte avec `mlflow.start_run()` et que l'autolog est désactivé |
| `az ml` introuvable                        | Installer l'extension `ml` à la version figée (voir [Préparation](../preflight.md))           |
| Job en file au-delà de 10 minutes          | Basculer sur l'exécution préparée ; ne pas resoumettre en boucle                              |
| Erreur d'autorisation à la soumission      | Vérifier le rôle AzureML Data Scientist auprès de l'animation (G7)                            |
| MAE différentes entre Fabric et Azure ML   | Vérifier l'or utilisé (empreinte), le découpage et la valeur de `alpha`                       |

## Point de contrôle

L'or de référence est dans `lab/solution/f4/gold_urgence.csv` ; les métriques attendues sont dans `lab/solution/f5/metriques.csv`. Une MAE obtenue à partir d'un point de contrôle ne valide pas l'objectif d'entraînement du binôme.

## Nettoyage

* Ne supprimez pas `outputs/` avant la comparaison, puis supprimez-le ; ne le versionnez jamais.
* Annulez tout job encore en file que vous ne suivez plus.

    ```powershell
    az ml job cancel --name <nom-du-job> --resource-group <groupe-de-ressources> --workspace-name <espace-azure-ml>
    ```

* Arrêtez la session du notebook.
