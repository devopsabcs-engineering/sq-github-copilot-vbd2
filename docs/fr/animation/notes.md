---
title: Notes d'animation
description: Minutage détaillé, points d'attention, règles de retard et bascules de l'atelier données
ms.date: 2026-12-03
ms.topic: how-to
keywords:
  - animation
  - minutage
  - contingence
estimated_reading_time: 8
---

## Rôles

* Animateur : théorie, démonstrations, gestion du temps et décisions de bascule.
* Assistant technique : un pour huit personnes ; dépannage des postes, des sessions de notebook et des jobs, sans jamais prendre le clavier d'un binôme plus de deux minutes.
* Organisateur : workspaces Fabric, data asset Azure ML et scripts de `scripts/organisateur/`, nettoyage du lendemain.

## Minutage détaillé

Le minutage reprend l'[agenda](../agenda.md) ; les numéros de diapositives renvoient au [storyboard](../cours/storyboard.md).

| Horaire     | Durée  | Séquence                                                                                            | Diapositives | Points d'attention                                                              |
|-------------|--------|-----------------------------------------------------------------------------------------------------|--------------|---------------------------------------------------------------------------------|
| 08:30-09:00 | 30 min | Théorie d'ouverture                                                                                 | 01-04        | Connexion Copilot et accès au workspace vérifiés pour chaque binôme avant 09:00 |
| 09:00-09:45 | 45 min | Théorie 25 + démo 20, dont [MCP Fabric](../demo/mcp-fabric.md)                                      | 05-10        | Démonstration MCP de 5 minutes au plus ; première retirée en cas de retard      |
| 09:45-10:45 | 60 min | Démo 5 + [lab F1](../labs/01-fabric-as-code.md)                                                     | 11-12        | Pipeline fédéré montré avant le lab ; tour des binômes à 10:15                  |
| 10:45-11:00 | 15 min | Pause                                                                                               |              | Repérer les binômes sans seconde publication                                    |
| 11:00-12:00 | 60 min | [Lab F2](../labs/02-bronze-profilage.md)                                                            | 13-14        | Surveiller les erreurs 430 ; aucune ligne de données projetée                   |
| 12:00-13:00 | 60 min | Dîner                                                                                               |              | Préparer la communication orale du sel                                          |
| 13:00-14:15 | 75 min | Démo 5 + [lab F3](../labs/03-argent-merge-or.md)                                                    | 15-17        | Sel communiqué oralement à 13:05 ; décision de repli Spark à 13:45 au plus tard |
| 14:15-14:30 | 15 min | Pause                                                                                               |              | Vérifier l'exécution préparée « préexécutée » et le quota serverless            |
| 14:30-15:30 | 60 min | Démo 5 + [lab F4](../labs/04-entrainement-fabric-azureml.md)                                        | 18-20        | Jobs soumis au plus tard à 14:55 ; bascule 10 minutes après la soumission       |
| 15:30-16:00 | 30 min | [Démo](../demo/modele-semantique.md) 15 + [lab F5](../labs/05-rejeu-consommation.md) 10 + théorie 5 | 21-22        | Requête SQL retirée en second en cas de retard                                  |
| 16:00-16:30 | 30 min | [Lab F6](../labs/06-nettoyage.md) 15 + synthèse 15                                                  | 23-24        | Inventaire consigné avant la fiche « mon cas » ; quiz post et rétroaction       |

## Règles de retard

1. Retirer d'abord la démonstration MCP, puis la requête SQL.
2. Ne jamais retirer les tests de dépersonnalisation ni le nettoyage.
3. Distribuer un point de contrôle à tout binôme qui accuse plus de 15 minutes de retard sur un lab.
4. Ne jamais déclarer validé un objectif sauté : consigner le point de contrôle utilisé dans le [suivi](../evaluation/suivi.md).

## Bascules

| Situation                                      | Bascule                                                            | Objectif touché                     |
|------------------------------------------------|--------------------------------------------------------------------|-------------------------------------|
| Harness Local interdit ou indisponible (G3)    | Édition de `notebook-content.py` et exécution dans le portail      | Agent sur notebook non validé       |
| Erreur 430 ou capacité saturée (G6)            | Binômes regroupés ; points de contrôle bronze, argent et or        | Objectif du lab concerné non validé |
| MERGE non pris en charge en notebook Python    | Notebook `ArgentMergeSpark`, une session Spark par binôme regroupé | Aucun, si les comptes sont atteints |
| Job Azure ML non Running après 10 minutes (G7) | Exécution préparée, étiquetée « préexécutée »                      | Job Azure ML non validé             |
| Serveur MCP indisponible (G3/G8)               | Documentation officielle dans le navigateur                        | Démonstration MCP non validée       |
| Modèle sémantique impossible à publier (G9)    | Démonstration enregistrée du modèle TMDL                           | Démonstration seulement             |

La page [Contingence](contingence.md) détaille les autres scénarios.

## Points d'attention permanents

* Ne jamais projeter une ligne de données, un sel, un identifiant de workspace, d'abonnement ou de locataire.
* Ne jamais écrire le sel de pseudonymisation : il se communique oralement et se saisit sans affichage.
* Rappeler à chaque lab que Copilot propose et qu'une personne décide.
* Rappeler que la dépersonnalisation du lab n'est pas une anonymisation réglementaire.
* Noter les écarts des agents et des outils pour la [rétroaction](../evaluation/suivi.md) et la répétition suivante.

!!! note "À valider en répétition (G11)"

    Les heures de préparation (communication du sel, décision de repli Spark, vérification de l'exécution préparée) et la tenue de chaque lab dans son créneau avec au moins 3 binômes simultanés restent à confirmer en répétition.
