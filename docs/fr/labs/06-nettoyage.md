---
title: "Lab F6 : nettoyage"
description: Inventorier ce que le binôme a créé, annuler les jobs Azure ML en cours et nettoyer seulement ce qui est autorisé, sans jamais supprimer un workspace partagé
ms.date: 2026-12-03
ms.topic: tutorial
keywords:
  - nettoyage
  - inventaire
  - azure machine learning
  - fabric
estimated_reading_time: 6
---

## En bref

* Durée : 15 minutes
* Créneau : 16:00-16:15
* Objectif : le participant sait inventorier les ressources qu'il a créées, arrêter ce qui consomme encore et laisser à l'organisateur ce qui relève de ses droits.

## Prérequis

* Fiche de suivi avec le nom de chaque job Azure ML soumis.
* Labs F1 à F5 terminés ou consignés comme non validés.

## Permissions

* Fabric : rôle Contributor sur le workspace du binôme ; la suppression du workspace exige un rôle Admin réservé à l'organisateur.
* Azure ML : annulation des jobs que vous avez soumis.

## Coûts

* Un job resté en file ou en cours consomme du calcul serverless jusqu'à son annulation.
* Une session de notebook ouverte consomme de la capacité Fabric jusqu'à son expiration.

## Étapes

1. Pour chaque job noté dans la fiche, vérifiez son état.

    ```powershell
    az ml job show --name <nom-du-job> --resource-group <groupe-de-ressources> --workspace-name <espace-azure-ml> --query status -o tsv
    ```

2. Annulez tout job à l'état Queued, Preparing, Starting ou Running. Un job annulé n'est jamais supprimé : son historique sert à l'inventaire.

    ```powershell
    az ml job cancel --name <nom-du-job> --resource-group <groupe-de-ressources> --workspace-name <espace-azure-ml>
    ```

3. Dans le portail Fabric, arrêtez toute session de notebook encore active dans le workspace du binôme.
4. Inventoriez le workspace : notez dans la fiche le nombre d'éléments par type, le nombre de tables et l'expérience MLflow. Attendu : un Lakehouse `Urgence`, un notebook `Preparation`, trois tables et une expérience.
5. Vérifiez que le notebook ne contient plus la cellule temporaire du sel ni la cellule de vérification des empreintes, puis vérifiez l'état de votre clone.

    ```powershell
    git status --short
    ```

6. Supprimez les sorties locales du script d'entraînement, qui ne sont jamais versionnées.

    ```powershell
    Remove-Item -Recurse -Force outputs
    ```

!!! success "Résultat attendu"

    Aucun job du binôme à l'état actif ; aucune session de notebook ouverte ; inventaire consigné ; aucun sel ni sortie de données dans le clone. Le workspace reste en place : l'organisateur le supprime le lendemain avec `scripts/organisateur/Nettoyer.ps1`, après un inventaire en mode `-WhatIf`.

!!! note "À valider en répétition (G11)"

    Les états exacts renvoyés par `az ml job show` et le refus de suppression du workspace pour un Contributor restent à confirmer avec les versions figées.

## Contrôle négatif

1. Dans les paramètres du workspace du binôme, tentez de le supprimer.
2. Fabric doit refuser l'action : le rôle Contributor ne permet pas de supprimer un workspace.
3. Ne demandez jamais un rôle Admin pour « terminer le nettoyage » : la suppression relève de l'organisateur.

## Dépannage

| Symptôme                     | Remède                                                                                |
|------------------------------|---------------------------------------------------------------------------------------|
| Nom du job perdu             | Retrouver le job dans l'expérience `atelier2-urgence` du studio Azure ML, à votre nom |
| Annulation refusée           | Le job est peut-être déjà terminé ; vérifier son état                                 |
| Session impossible à arrêter | Laisser expirer la session et le signaler à l'animation                               |
| `git status` montre des CSV  | Ne rien valider ; retirer les fichiers produits localement                            |

## Point de contrôle

Ce lab n'a pas de fichier de point de contrôle : l'objectif porte sur l'inventaire.

## Nettoyage

* Gardez la fiche de suivi : elle sert à la [rétroaction](../evaluation/suivi.md) et à la fiche [Mon cas](../evaluation/mon-cas.md).
* Ne supprimez aucun élément d'un autre binôme ni du workspace de démonstration.
