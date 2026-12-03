---
title: Glossaire
description: Glossaire français du Québec des termes utilisés dans l'atelier 2.
ms.date: 2026-12-03
ms.topic: reference
---

## Termes

| Terme               | Définition                                                                                                                           |
|---------------------|--------------------------------------------------------------------------------------------------------------------------------------|
| Agent personnalisé  | Profil de Copilot défini dans `.github/agents/`, avec un rôle, des consignes et une liste d'outils autorisés.                        |
| Anonymisation       | Traitement rendant irréversible l'identification d'une personne, encadré au Québec par un règlement ; hors de portée de cet atelier. |
| Argent              | Couche du médaillon contenant des données nettoyées, validées et dépersonnalisées.                                                   |
| Bac à sable         | Environnement de formation isolé, sans donnée réelle ni accès à la production.                                                       |
| Binôme              | Deux participants qui travaillent ensemble sur un même workspace.                                                                    |
| Bronze              | Couche du médaillon contenant les données brutes, telles que reçues.                                                                 |
| Calcul serverless   | Calcul Azure ML alloué à la demande pour un job, sans cluster à créer.                                                               |
| Capacité Fabric     | Ressource de calcul qui exécute les éléments d'un ou plusieurs workspaces Fabric.                                                    |
| Contrat de données  | Description attendue d'un jeu : grain, colonnes, règles et comptes.                                                                  |
| Data asset          | Référence versionnée à des données dans Azure ML.                                                                                    |
| Découpage temporel  | Séparation apprentissage, validation et test selon les dates, sans mélanger passé et futur.                                          |
| Demande de tirage   | Proposition de changement soumise à revue avant fusion dans une branche (« pull request »).                                          |
| Dépersonnalisation  | Réduction du caractère identifiant de données, par exemple par suppression ou pseudonymisation ; ne vaut pas anonymisation.          |
| Dîner               | Repas du midi.                                                                                                                       |
| `fabric-cicd`       | Bibliothèque Python de Microsoft qui publie des définitions d'éléments Fabric depuis un dépôt.                                       |
| Fichier d'invite    | Consigne versionnée dans `.github/prompts/`, rejouable et révisable.                                                                 |
| Fuite de cible      | Utilisation, pour prédire, d'une information qui n'aurait pas été disponible au moment de la prévision.                              |
| Fuite d'identifiant | Présence d'un identifiant ou d'un nom dans un champ qui ne devrait pas en contenir, comme une note libre.                            |
| Harness             | Environnement d'exécution d'un agent Copilot dans VS Code, par exemple la session Local.                                             |
| Job Azure ML        | Exécution d'un script d'entraînement soumise à Azure ML, avec ses entrées, son environnement et son calcul.                          |
| Lakehouse           | Élément Fabric qui stocke fichiers et tables Delta, interrogeables en SQL en lecture seule.                                          |
| Lot                 | Ensemble de lignes reçues ensemble ; le lot 2 apporte des nouveautés et des corrections.                                             |
| MAE                 | Erreur absolue moyenne, exprimée ici en nombre de visites.                                                                           |
| MCP                 | Protocole qui expose à Copilot des outils externes, comme une recherche documentaire.                                                |
| Médaillon           | Organisation des données en couches bronze, argent et or.                                                                            |
| MERGE               | Instruction qui insère les nouvelles lignes et met à jour les lignes modifiées d'une table Delta.                                    |
| MLflow              | Outil de suivi d'expériences : paramètres, métriques, code et artefacts.                                                             |
| Modèle de référence | Prévision simple, comme la valeur de la veille, à battre par un modèle appris.                                                       |
| Or                  | Couche du médaillon contenant les exemples prêts pour l'apprentissage.                                                               |
| Point de contrôle   | État préparé permettant de reprendre un lab ; ne prouve pas la manipulation sautée.                                                  |
| Pseudonymisation    | Remplacement d'un identifiant par une valeur dérivée, ici un hachage salé ; la personne reste potentiellement identifiable.          |
| Quarantaine         | Table qui reçoit les lignes en défaut, avec leur motif, au lieu de les supprimer silencieusement.                                    |
| Rejeu               | Nouvelle exécution du même traitement sur le même lot, qui ne doit rien changer.                                                     |
| Skill               | Dossier `.github/skills/` regroupant règles et ressources que Copilot charge lorsque la tâche s'y prête.                             |
| Workspace           | Espace Fabric ou Azure ML qui regroupe les éléments d'une équipe ou d'un binôme.                                                     |
