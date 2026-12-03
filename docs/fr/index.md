---
title: "Fabric as code, dépersonnalisation et ML classique"
description: Accueil de l'atelier 2 sur GitHub Copilot, Fabric as code, la dépersonnalisation de données synthétiques et l'apprentissage automatique classique.
ms.date: 2026-12-03
ms.topic: overview
---

## À propos de l'atelier

Cet atelier d'une journée montre comment GitHub Copilot aide une équipe de données d'une organisation de santé à versionner des éléments Fabric, à préparer des données en médaillon et à entraîner un modèle classique, sous contrôle humain.

Le cas porte sur des visites quotidiennes à l'urgence dans quatre sites fictifs. Toutes les données sont générées : aucun dossier patient, aucun texte libre réel, aucun code d'établissement réel.

!!! warning "Ce lab n'est pas une anonymisation réglementaire"
    Les gestes de dépersonnalisation pratiqués ici servent l'apprentissage. Ils ne constituent pas une anonymisation au sens du cadre québécois. Voir la page [Gouvernance](gouvernance.md).

## Objectifs

À la fin de la journée, le participant sait :

* publier un Lakehouse et un notebook Python avec `fabric-cicd`, deux fois, sans changer les identifiants des éléments ;
* faire générer par Copilot du code de profilage et de dépersonnalisation, puis le relire et le corriger ;
* détecter et retirer des fuites d'identifiants fictifs avant tout entraînement ;
* construire un médaillon bronze, argent et or avec un lot incrémental fusionné par MERGE, et prouver qu'un rejeu ne change rien ;
* évaluer un modèle classique sur une fenêtre future, le comparer à des modèles de référence et journaliser l'expérience avec MLflow ;
* soumettre le même entraînement en job Azure Machine Learning et comparer les erreurs ;
* inventorier et nettoyer ce qu'il a créé.

## Public visé

Personnes à l'aise avec Git, Python et SQL. Les produits Fabric et Azure Machine Learning ne sont pas enseignés depuis zéro : une autoévaluation et une prélecture de 30 minutes précèdent la journée. Voir [Préparation](preflight.md).

## Résultat final

Chaque binôme repart avec un workspace Fabric publié par code, une table or sans fuite, des tests verts, une expérience MLflow, un job Azure ML terminé ou une exécution préparée examinée, et une fiche [Mon cas](evaluation/mon-cas.md).

## Architecture générique

Le schéma suivant est générique. Il illustre uniquement le sous-ensemble pratiqué pendant l'atelier.

```mermaid
flowchart LR
    gen["Générateur synthétique<br/>lots 1 et 2"] --> bronze["Bronze<br/>données brutes"]
    bronze --> argent["Argent<br/>nettoyé et dépersonnalisé"]
    bronze -.-> quarantaine["Quarantaine<br/>lignes en défaut"]
    argent --> or["Or<br/>exemples prêts pour le ML"]
    or --> mlflow["Fabric<br/>notebook et MLflow"]
    or --> asset["Data asset Azure ML"]
    asset --> job["Job Azure ML<br/>calcul serverless"]
    or --> semantique["Modèle sémantique<br/>et requête SQL en lecture seule"]
    code["Dépôt Git<br/>définitions Fabric"] -->|fabric-cicd| lakehouse["Lakehouse et notebook<br/>workspace du binôme"]
    lakehouse --- bronze
```

Publier des définitions, exécuter un notebook et valider des données sont trois étapes distinctes. Copilot propose ; des tests déterministes et une personne décident.

## Pour commencer

* Consulter l'[agenda](agenda.md).
* Vérifier son poste avec la page [Préparation](preflight.md).
* Lire la page [Gouvernance](gouvernance.md) avant le jour J.
* Suivre les [guides de labs](labs/index.md) F1 à F6 pendant la journée.
* Parcourir le [storyboard](cours/storyboard.md) du deck, son équivalent accessible.
