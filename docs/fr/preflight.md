---
title: Préparation
description: Prérequis, autoévaluation, prélecture et liste de vérification du poste pour l'atelier 2.
ms.date: 2026-12-03
ms.topic: how-to
---

## Prérequis des participants

* Bases de Git : cloner, créer une branche, valider un changement.
* Bases de Python : fonctions, paquets, exécution de tests.
* Bases de SQL : sélection, agrégation, jointure.
* Licence GitHub Copilot Business ou Enterprise attribuée et active.

Les produits Fabric et Azure Machine Learning ne sont pas enseignés depuis zéro. La prélecture couvre le vocabulaire nécessaire.

## Autoévaluation à J-10

Chaque participant répond, sur une échelle de 1 à 4, aux énoncés suivants :

1. Je sais créer une branche et proposer une demande de tirage.
2. Je sais écrire et exécuter un test Python.
3. Je sais écrire une requête SQL avec agrégation.
4. J'ai déjà ouvert un notebook Fabric ou Jupyter.
5. J'ai déjà utilisé Copilot Chat dans VS Code.

Une réponse de 1 à l'un des trois premiers énoncés déclenche une prise de contact de l'animation avant la journée.

## Prélecture de 30 minutes

* Page [Gouvernance](gouvernance.md) : dépersonnalisation, anonymisation et résidence des données.
* Page [Glossaire](glossaire.md) : médaillon, fuite de cible, découpage temporel, MAE.
* Documentation officielle : [notebook Fabric avec un agent personnalisé dans VS Code](https://learn.microsoft.com/fabric/data-engineering/notebook-custom-agent-with-vs-code) et [concepts Azure Machine Learning v2](https://learn.microsoft.com/azure/machine-learning/concept-v2?view=azureml-api-2).

## Logiciels du poste

Les versions exactes sont figées à J-14 après la répétition. Ne rien installer sans numéro de version fourni par l'animation.

| Logiciel                                       | Usage                                    |
|------------------------------------------------|------------------------------------------|
| VS Code                                        | Éditeur et Copilot Chat                  |
| Extension GitHub Copilot et Copilot Chat       | Génération et revue sous contrôle humain |
| Extension Fabric Data Engineering pour VS Code | Notebooks Fabric depuis le poste         |
| Extension Jupyter                              | Exécution et inspection des notebooks    |
| Python, version figée à J-14                   | Tests locaux et script `fabric-cicd`     |
| `fabric-cicd`, version figée à J-14            | Publication du Lakehouse et du notebook  |
| Azure CLI et extension `ml`                    | Connexion et soumission du job Azure ML  |
| Git                                            | Versionnement des définitions et du code |

!!! note "Version de fabric-cicd"
    Installer uniquement la version figée, par exemple avec `pip install "fabric-cicd==<version figée>"`. Ne jamais appeler `unpublish_all_orphan_items` pendant l'atelier.

## Vérification du harness Copilot (G3)

Le guide du notebook Fabric avec un agent s'appuie sur la session Local de Copilot dans VS Code. Ce harness est déprécié, avec un retrait annoncé en février 2027, et peut être interdit par une politique de l'organisation.

1. Ouvrir Copilot Chat dans VS Code et sélectionner la session Local.
2. Ouvrir un notebook Fabric de test fourni par l'animation.
3. Demander à l'agent par défaut de décrire la cellule active.
4. Constater une réponse en français qui cite le contenu de la cellule.

Si cette vérification échoue, le plan B s'applique : édition du fichier `notebook-content.py` et exécution depuis le portail. L'objectif « agent sur notebook » est alors marqué non validé.

## Liste de vérification du poste (G8)

Cette liste ne contient aucune valeur d'environnement. L'animation transmet séparément le nom du workspace et les accès.

* [ ] Connexion à GitHub et Copilot Chat actif dans VS Code.
* [ ] Accès au dépôt de l'atelier et clonage réussi.
* [ ] `python --version` affiche la version figée.
* [ ] `pip install` réussit depuis l'index autorisé ou le miroir fourni.
* [ ] `az login` réussit avec l'identité de formation.
* [ ] `az extension show --name ml` affiche l'extension installée.
* [ ] Le portail Fabric s'ouvre et le workspace du binôme est visible.
* [ ] Le harness Copilot imposé fonctionne (section précédente).
* [ ] Aucun proxy ou contrôle TLS ne bloque PyPI, Fabric, Azure ou Copilot.

En cas d'échec d'un élément, prévenir l'animation au moins 7 jours avant la journée.
