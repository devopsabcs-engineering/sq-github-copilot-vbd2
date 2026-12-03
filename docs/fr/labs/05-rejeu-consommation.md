---
title: "Lab F5 : rejeu et consommation"
description: Prouver que le rejeu du lot 2 ne change rien, rassembler les preuves de la journée et relier l'or à sa consommation par un modèle sémantique et une requête SQL en lecture seule
ms.date: 2026-12-03
ms.topic: tutorial
keywords:
  - rejeu
  - preuves
  - tmdl
  - sql
estimated_reading_time: 6
---

## En bref

* Durée : 10 minutes de lab, dans un bloc de 30 minutes qui comprend 15 minutes de démonstration et 5 minutes de théorie sur les limites
* Créneau : 15:45-15:55 ; démonstration de 15:30 à 15:45 ; limites de 15:55 à 16:00
* Objectif : le participant sait prouver l'idempotence d'une fusion incrémentale, rassembler des preuves vérifiables et distinguer la consommation en lecture seule d'une application transactionnelle.

## Prérequis

* Labs F3 et F4 terminés, ou points de contrôle correspondants consignés dans la fiche de suivi.
* Démonstration [Modèle sémantique et requête SQL](../demo/modele-semantique.md) suivie de 15:30 à 15:45.

## Permissions

* Fabric : rôle Contributor sur le workspace du binôme.
* Aucun droit Azure supplémentaire.

## Coûts

* Une courte session de notebook Python ; aucune ressource nouvelle.

## Étapes

1. Dans le notebook `Preparation`, saisissez le sel par la cellule temporaire du lab F3, puis exécutez une seconde fois la fusion du même lot 2 sur l'argent final.
2. Constatez 0 insertion et 0 mise à jour, puis relancez les cellules de test de l'argent et de l'or : elles restent vertes.
3. Localement, exécutez la suite complète des tests du dépôt.

    ```powershell
    python -m pytest -q
    ```

4. Remplissez votre fiche de suivi avec les preuves de la journée, sans aucune valeur de données ni identifiant d'environnement :

    * identifiants inchangés après deux publications (F1) ;
    * 30 fuites détectées en bronze, puis 0 motif résiduel en argent et en or (F2, F3) ;
    * 112 insertions et 20 mises à jour, puis 0 et 0 au rejeu (F3, F5) ;
    * expérience MLflow et état du job Azure ML (F4) ;
    * points de contrôle utilisés, le cas échéant.

!!! success "Résultat attendu"

    Rejeu à 0 insertion et 0 mise à jour ; tests du notebook verts ; `python -m pytest -q` sans échec, dont `test_rejeu_du_lot2_sans_effet` ; fiche de suivi complétée.

!!! note "À valider en répétition (G11)"

    La durée du rejeu dans Fabric, sessions de notebook de 8 binômes simultanées, reste à mesurer.

## Contrôle négatif

1. Relancez la cellule de test F3 sur les compteurs du rejeu.
2. L'assertion `(inserted, updated) == (LOT2_NEW_ROWS, LOT2_UPDATES)` doit échouer avec `(0, 0)` : elle prouve la première fusion, pas le rejeu.
3. Restaurez les compteurs de la première fusion avant toute nouvelle exécution du notebook complet.

## Dépannage

| Symptôme                      | Remède                                                                      |
|-------------------------------|-----------------------------------------------------------------------------|
| Rejeu avec des mises à jour   | La condition sur `row_version` doit être strictement supérieure             |
| Rejeu avec des insertions     | Les clés du lot 2 ne sont pas comparées au même type que celles de l'argent |
| `pytest` introuvable          | Activer `.venv` et réinstaller avec `python -m pip install -e ".[test]"`    |
| Session refusée en erreur 430 | Capacité saturée : faire le rejeu sur le poste d'un seul membre du binôme   |

## Point de contrôle

Les métriques de référence sont dans `lab/solution/f5/metriques.csv`. Ce lab n'a pas d'autre fichier : l'objectif porte sur la preuve du rejeu.

## Nettoyage

* Supprimez la cellule temporaire du sel et arrêtez la session du notebook.
* Conservez les tables et l'expérience jusqu'au lab F6.
