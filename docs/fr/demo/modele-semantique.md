---
title: Modèle sémantique et requête SQL
description: Déroulé de la démonstration animateur de 15:30 sur le modèle sémantique TMDL en Direct Lake et la requête en lecture seule sur le point de terminaison SQL du Lakehouse
ms.date: 2026-12-03
ms.topic: how-to
keywords:
  - tmdl
  - direct lake
  - point de terminaison sql
  - démonstration
estimated_reading_time: 6
---

## En bref

* Durée : 15 minutes, soit 10 pour le modèle sémantique et 5 pour la requête SQL
* Créneau : 15:30-15:45
* Public : tous les binômes ; l'animateur seul manipule
* Message clé : l'or se consomme en lecture seule. Ce n'est ni Fabric SQL Database ni une application transactionnelle.

## Préparation

* Workspace de démonstration de l'animateur, distinct des workspaces des binômes, avec la table `gold_urgence` écrite par le notebook de solution.
* Modèle sémantique `UrgenceModele` publié avant la séance, puis republié en direct.
* Décision G9 consignée : report de Fabric Apps, du CRUD, de SQL Database et de TypeScript au profit du modèle TMDL.

## Modèle sémantique TMDL (10 minutes)

1. Ouvrir le dossier `fabric/UrgenceModele.SemanticModel/definition/` dans VS Code et parcourir `model.tmdl`, `expressions.tmdl` et `tables/gold_urgence.tmdl`.
2. Montrer la table `gold_urgence` en mode Direct Lake, ses colonnes et la mesure `Visites moyennes`.
3. Montrer dans `fabric/parameter.yml` le remplacement des valeurs `SQL_ENDPOINT_A_REMPLACER` et `SQL_ENDPOINT_ID_A_REMPLACER` par le point de terminaison SQL du Lakehouse `Urgence`.
4. Republier avec le même script que les participants, en ajoutant le modèle sémantique à la portée.

    ```powershell
    python deploy/deploy.py --workspace-id <workspace-de-démonstration> --repository-directory fabric --inclure-modele-semantique
    ```

5. Dans le portail, ouvrir le modèle et afficher la mesure par site.

## Requête SQL en lecture seule (5 minutes)

1. Ouvrir le point de terminaison SQL du Lakehouse `Urgence` dans le portail.
2. Exécuter la requête suivante.

    ```sql
    SELECT site_code, COUNT_BIG(*) AS jours, SUM(target) AS visites
    FROM dbo.gold_urgence
    GROUP BY site_code
    ORDER BY site_code;
    ```

3. Faire constater 4 sites, S01 à S04, et 721 jours par site, soit 2 884 exemples.
4. Rappeler que le point de terminaison SQL du Lakehouse est en lecture seule.

!!! note "À valider en répétition (G11)"

    La publication du modèle sémantique par `fabric-cicd`, le remplacement dynamique du point de terminaison SQL, le cadrage Direct Lake et le résultat de la requête restent à confirmer dans le workspace de démonstration.

## Repli et règle de retard

* Si la publication échoue, présenter la démonstration enregistrée du modèle TMDL (plan B de G9).
* En cas de retard, la requête SQL est retirée juste après la démonstration MCP, conformément à l'[agenda](../agenda.md). Le modèle sémantique est conservé.

## Points à ne pas dire

* Ne pas présenter le modèle comme un tableau de bord clinique ni comme un outil de décision pour un patient.
* Ne pas montrer d'identifiant de workspace, de locataire ou d'abonnement à l'écran.
