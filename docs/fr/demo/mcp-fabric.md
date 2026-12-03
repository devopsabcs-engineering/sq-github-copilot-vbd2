---
title: MCP Fabric en documentation
description: Déroulé de la démonstration animateur de 5 minutes au plus sur le serveur MCP Fabric limité à l'espace de documentation, sans accès à un environnement
ms.date: 2026-12-03
ms.topic: how-to
keywords:
  - mcp
  - fabric
  - documentation
  - démonstration
estimated_reading_time: 5
---

## En bref

* Durée : 5 minutes au plus, dans le bloc de 09:00-09:45
* Public : tous les binômes ; l'animateur seul manipule
* Message clé : un serveur MCP peut fournir un contexte officiel sans identité ni accès à un workspace. Sa portée se décide dans la configuration, pas dans l'invite.

## Configuration

Le fichier `.mcp.json` à la racine du dépôt déclare un seul serveur, `fabric-docs`.

| Élément         | Valeur                                    | Statut                               |
|-----------------|-------------------------------------------|--------------------------------------|
| Paquet          | `@microsoft/fabric-mcp@1.9.0`             | Version épinglée, à vérifier (G3/G8) |
| Espace exposé   | `docs`, par l'option `--namespace docs`   | Documenté dans le README du serveur  |
| Identité        | Aucune                                    | Aucune variable d'authentification   |
| Prérequis poste | Node.js 22 ou plus, accès au registre npm | À vérifier (G8)                      |

La référence complète figure dans `.github/skills/deidentification-qualite/references/mcp-fabric-docs.md`.

## Déroulé

1. Afficher la liste des outils du serveur `fabric-docs` dans VS Code et faire constater l'absence d'outils `core_` et `jobs_`.
2. Demander à Copilot : « Avec l'outil de définitions d'éléments, montre les parties attendues d'une définition de notebook Fabric. »
3. Comparer la réponse avec la définition versionnée dans `fabric/Preparation.Notebook/` : fichier `.platform` et `notebook-content.py`.
4. Conclure : la réponse se vérifie contre le dépôt ; elle ne remplace ni les tests ni la publication.

!!! note "À valider en répétition (G3/G8)"

    La lecture de `.mcp.json` par la version figée de VS Code, l'existence du paquet à la version épinglée et la limitation effective des outils à l'espace `docs` restent à confirmer sur un poste participant.

## Interdits

* Ne jamais ajouter les espaces `core`, `jobs`, `onelake` ou `datafactory`, qui exposent des outils de création, de suppression ou d'exécution.
* Ne jamais ajouter de secret, de fichier d'environnement ni d'identifiant de locataire dans `.mcp.json`.
* Ne jamais remplacer la version épinglée par `latest`.

## Repli et règle de retard

* Si le serveur ne démarre pas ou si une politique interdit MCP, présenter la page officielle des définitions d'éléments Fabric dans le navigateur et marquer la démonstration comme non validée.
* En cas de retard, cette démonstration est la première retirée, conformément à l'[agenda](../agenda.md).
