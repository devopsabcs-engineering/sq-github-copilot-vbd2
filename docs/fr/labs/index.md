---
title: Labs de l'atelier données
description: Vue d'ensemble des six labs F1 à F6 et gabarit commun de rédaction des guides
ms.date: 2026-12-03
ms.topic: overview
keywords:
  - labs
  - gabarit
  - fabric
  - médaillon
estimated_reading_time: 5
---

## Vue d'ensemble

Les six labs suivent le fil de la journée : publier le Lakehouse et le notebook par code, profiler le bronze, construire l'argent et l'or avec le lot 2, entraîner un modèle classique dans Fabric et dans Azure Machine Learning, prouver le rejeu, puis nettoyer. Chaque binôme travaille dans son propre workspace Fabric, créé la veille par l'organisateur, et dans son clone du dépôt de l'atelier.

| Lab | Créneau     | Durée  | Guide                                                                | Preuve principale                                                    |
|-----|-------------|--------|----------------------------------------------------------------------|----------------------------------------------------------------------|
| F1  | 09:50-10:45 | 55 min | [Fabric as code](01-fabric-as-code.md)                               | Deux publications, identifiants inchangés                            |
| F2  | 11:00-12:00 | 60 min | [Bronze et profilage](02-bronze-profilage.md)                        | 2 860 entrées, 30 fuites détectées, tests rouges                     |
| F3  | 13:05-14:15 | 70 min | [Argent, MERGE et or](03-argent-merge-or.md)                         | 60 en quarantaine, 112 insertions et 20 mises à jour, 2 884 exemples |
| F4  | 14:35-15:30 | 55 min | [Entraînement Fabric et Azure ML](04-entrainement-fabric-azureml.md) | MAE comparées, expérience MLflow, job Completed                      |
| F5  | 15:45-15:55 | 10 min | [Rejeu et consommation](05-rejeu-consommation.md)                    | Rejeu sans effet, tests verts, preuves consignées                    |
| F6  | 16:00-16:15 | 15 min | [Nettoyage](06-nettoyage.md)                                         | Jobs annulés, inventaire consigné                                    |

Les démonstrations animateur sont décrites dans [Modèle sémantique et requête SQL](../demo/modele-semantique.md) et [MCP Fabric en documentation](../demo/mcp-fabric.md).

```mermaid
flowchart LR
    f1[F1 : publication par code] --> f2[F2 : bronze et profilage]
    f2 --> f3[F3 : argent, MERGE et or]
    f3 --> f4[F4 : entraînement Fabric et Azure ML]
    f4 --> f5[F5 : rejeu et preuves]
    f5 --> f6[F6 : nettoyage]
```

Description textuelle du schéma : les labs s'enchaînent de F1 à F6. Chaque lab part du résultat du précédent ou de son point de contrôle.

## Règles communes

* Copilot propose ; des tests déterministes et une personne décident.
* Aucune donnée réelle, aucun identifiant d'environnement et aucun sel de pseudonymisation dans une invite Copilot.
* N'afficher que des comptes et des agrégats, jamais des lignes de données, même générées.
* Publier des définitions, exécuter un notebook et valider des données sont trois étapes distinctes.
* Un point de contrôle permet de poursuivre ; il ne valide pas l'objectif sauté. Notez-le dans votre fiche de suivi.

!!! warning "Dépersonnalisation pédagogique"

    Les gestes pratiqués ne constituent pas une anonymisation au sens du cadre québécois. Voir la page [Gouvernance](../gouvernance.md).

## Contrat de données

Les comptes attendus viennent de `src/urgence_synth/contrat.py` et de `data/provenance.md`. Ils sont observés localement avec pytest, pas encore dans Fabric (À valider en répétition (G11)).

| Élément                                   | Attendu           |
|-------------------------------------------|-------------------|
| Bronze lot 1, lot 2, total                | 2 860, 132, 2 992 |
| Lignes du lot 1 avec fuite                | 30                |
| Quarantaine                               | 60                |
| Argent après lot 1, argent final          | 2 800, 2 912      |
| Lot 2 : insertions, mises à jour          | 112, 20           |
| Rejeu du lot 2 : insertions, mises à jour | 0, 0              |
| Or                                        | 2 884             |
| Apprentissage, validation, test           | 2 156, 364, 364   |

## Points de contrôle

Chaque lab fournit un point de contrôle dans le dépôt de l'atelier, sous `lab/solution/`. L'animation le distribue si un binôme accuse plus de 15 minutes de retard. Les empreintes SHA-256 de chaque fichier figurent dans `data/provenance.md`.

| Lab | Point de contrôle                                                                       |
|-----|-----------------------------------------------------------------------------------------|
| F1  | `lab/solution/f1/` (bronze des lots 1 et 2) et définitions de solution `fabric/`        |
| F2  | `lab/solution/f2/` (argent du lot 1 et quarantaine)                                     |
| F3  | `lab/solution/f3/` (argent final et quarantaine) et `lab/solution/f4/gold_urgence.csv`  |
| F4  | `lab/solution/f4/gold_urgence.csv` (entrée) et `lab/solution/f5/metriques.csv` (sortie) |
| F5  | `lab/solution/f5/metriques.csv`                                                         |
| F6  | Aucun fichier : l'objectif porte sur l'inventaire                                       |

## Gabarit d'un guide

Chaque guide respecte la structure suivante, dans cet ordre. Les rédacteurs de nouveaux labs la reprennent telle quelle.

1. En-tête : durée, créneau, objectif formulé « le participant sait… ».
2. Prérequis : état attendu du dépôt, du workspace et des outils.
3. Permissions : droits Fabric et Azure nécessaires.
4. Coûts : capacité consommée et durée de vie des éléments.
5. Étapes numérotées, avec l'invite Copilot citée par son chemin dans le dépôt (par exemple `.github/prompts/f2-profilage.prompt.md`) et les commandes complètes.
6. Résultat attendu, dans une admonition « Résultat attendu ».
7. Contrôle négatif : une action qui doit échouer ou être refusée.
8. Dépannage : symptômes fréquents et remèdes.
9. Point de contrôle : chemin sous `lab/solution/`, toujours en code en ligne.
10. Nettoyage : ce qu'il faut supprimer ou conserver à la fin du lab.

Tout élément qui n'a pas encore été exécuté dans Fabric ou dans Azure porte la mention « À valider en répétition (G11) ».

!!! note "Chemins du dépôt"

    Les fichiers hors du site, comme les invites, les notebooks, le code Python et les pipelines, sont cités en code en ligne, jamais par un lien relatif. Ouvrez-les depuis VS Code.
