---
title: "Lab F1 : Fabric as code"
description: Publier un Lakehouse et un notebook Python avec fabric-cicd, deux fois, et prouver que les identifiants des éléments ne changent pas
ms.date: 2026-12-03
ms.topic: tutorial
keywords:
  - fabric-cicd
  - lakehouse
  - notebook
  - publication
estimated_reading_time: 10
---

## En bref

* Durée : 55 minutes
* Créneau : 09:50-10:45, après une démonstration de 5 minutes
* Objectif : le participant sait publier des définitions Fabric versionnées avec `fabric-cicd`, republier sans créer de doublon et distinguer publication des définitions et chargement des données.

## Prérequis

* Clone du dépôt de l'atelier à jour sur la branche `main`.
* Workspace Fabric du binôme visible dans le portail ; son nom est transmis par l'animation.
* Python à la version figée, Azure CLI et VS Code installés (voir [Préparation](../preflight.md)).
* Dossier de départ `lab/depart/fabric/` : un Lakehouse `Urgence` et un notebook Python `Preparation`.

## Permissions

* Fabric : rôle Contributor sur le workspace du binôme, attribué par l'organisateur.
* Azure : identité de formation capable d'exécuter `az login` ; aucun rôle sur un abonnement n'est requis pour ce lab.
* Le script utilise `AzureCliCredential` : aucun secret, aucun jeton n'est écrit sur disque.

## Coûts

* La publication consomme peu de capacité ; aucune session de notebook n'est démarrée.
* Le Lakehouse et le notebook restent en place jusqu'au nettoyage organisateur du lendemain.

## Étapes

1. Ouvrez le dépôt dans VS Code et créez une branche de travail.

    ```powershell
    git switch -c feature/f1-publication
    ```

2. Créez et activez l'environnement Python, puis installez les dépendances figées du déploiement et des tests.

    ```powershell
    python -m venv .venv
    .venv\Scripts\Activate.ps1
    python -m pip install -r deploy/requirements.txt
    python -m pip install -e ".[test]"
    ```

3. Ouvrez `deploy/deploy.py` et demandez à Copilot, en mode Ask : « Explique ce que publie ce script, avec quelle identité, et ce qu'il ne fait jamais. » Aucune invite versionnée n'existe pour ce lab : vérifiez la réponse en lisant le code, en particulier l'absence de `unpublish_all_orphan_items`.
4. Ouvrez `lab/depart/fabric/parameter.yml` et repérez les deux identifiants fictifs remplacés à la publication : Lakehouse par défaut et workspace du notebook.
5. Connectez-vous avec l'identité de formation.

    ```powershell
    az login
    ```

6. Dans le portail Fabric, ouvrez le workspace du binôme et relevez son identifiant dans l'adresse, après `/groups/`. Ne le collez jamais dans Copilot.
7. Lancez la première publication avec la commande exacte suivante, en remplaçant le paramètre par l'identifiant relevé.

    ```powershell
    python deploy/deploy.py --repository-directory lab/depart/fabric --workspace-id <workspace-du-binôme>
    ```

8. Dans le portail, constatez exactement un Lakehouse `Urgence` et un notebook `Preparation`. Ouvrez chaque élément et notez son identifiant, visible dans l'adresse, dans votre fiche de suivi.
9. Constatez que le Lakehouse ne contient ni table ni fichier : publier ne charge pas de données.
10. Relancez la même commande sans rien modifier, puis comparez les identifiants avec ceux de l'étape 8.

!!! success "Résultat attendu"

    Deux publications réussies ; un seul Lakehouse et un seul notebook dans le workspace ; identifiants identiques après la seconde publication ; Lakehouse vide ; notebook rattaché au Lakehouse `Urgence` du binôme.

!!! note "À valider en répétition (G11)"

    La publication réelle avec `fabric-cicd` 1.5.0, le remplacement dynamique des identifiants de `parameter.yml` et la conservation des identifiants restent à confirmer contre un workspace de binôme. Version candidate figée à J-14.

## Démonstration du pipeline fédéré

Pendant les 5 minutes de démonstration, l'animateur exécute le même script dans Azure DevOps avec `pipelines/fabric-deploy.yml` : tâche AzureCLI@2, connexion de service à fédération d'identité, aucun secret dans le YAML. Les participants n'exécutent pas ce pipeline.

## Contrôle négatif

1. Lancez le script avec un identifiant de workspace invalide.

    ```powershell
    python deploy/deploy.py --repository-directory lab/depart/fabric --workspace-id pas-un-guid
    ```

2. Le script doit s'arrêter avant tout appel à Fabric avec le message « --workspace-id doit être un GUID. » et le code de sortie 2.
3. Variante : un dossier inexistant, par exemple `--repository-directory lab/depart/absent`, doit produire « Dossier introuvable » et le code de sortie 2.

## Dépannage

| Symptôme                                    | Remède                                                                                 |
|---------------------------------------------|----------------------------------------------------------------------------------------|
| `AzureCliCredential` ne trouve pas de jeton | Relancer `az login` avec l'identité de formation                                       |
| Erreur 401 ou 403 de l'API Fabric           | Vérifier le rôle Contributor sur le workspace auprès de l'animation                    |
| `ModuleNotFoundError: fabric_cicd`          | Réinstaller `deploy/requirements.txt` dans l'environnement actif                       |
| Deux notebooks après la seconde publication | Vérifier que le dossier `.platform` n'a pas été modifié ; prévenir l'animation         |
| Notebook non rattaché au Lakehouse          | Vérifier `lab/depart/fabric/parameter.yml` et la clé d'environnement `LAB`             |
| PyPI bloqué                                 | Appliquer la procédure de miroir de la page [Contingence](../animation/contingence.md) |

## Point de contrôle

Les définitions de référence sont dans `fabric/` ; le bronze des lots 1 et 2, utilisé au lab F2, est dans `lab/solution/f1/`. Si la publication échoue, l'animation publie le dossier de départ pour le binôme ; l'objectif F1 reste alors non validé.

## Nettoyage

* Ne supprimez rien : le Lakehouse et le notebook servent aux labs suivants.
* Ne supprimez jamais un élément à la main pour « recommencer » : republiez.
