---
title: "Lab F3 : argent, MERGE et or"
description: Mettre en quarantaine les lignes en défaut, dépersonnaliser l'argent, fusionner le lot 2 par MERGE, prouver le rejeu sans effet et produire l'or avec un découpage temporel
ms.date: 2026-12-03
ms.topic: tutorial
keywords:
  - argent
  - quarantaine
  - merge
  - or
estimated_reading_time: 12
---

## En bref

* Durée : 70 minutes
* Créneau : 13:05-14:15, après une démonstration de 5 minutes
* Objectif : le participant sait écrire les assertions avant les transformations, retirer la note libre et pseudonymiser le code opérateur avec un sel fourni à l'exécution, fusionner un lot incrémental au grain jour et site, prouver qu'un rejeu ne change rien et construire des exemples sans fuite de cible.

## Prérequis

* Lab F2 terminé : bronze chargé dans `Files/urgence/`, profilage exécuté, cellule de test F2 en échec.
* Sel de pseudonymisation communiqué oralement par l'animation. Il n'est jamais écrit dans un fichier, une invite ni une fiche.
* Skill `deidentification-qualite` et agent `revue-donnees-sante` disponibles dans VS Code (G3).

## Permissions

* Fabric : rôle Contributor sur le workspace du binôme, pour exécuter le notebook et écrire les tables Delta.
* Aucun droit Azure supplémentaire.

## Coûts

* Une session de notebook Python par binôme ; une session Spark seulement en cas de repli du MERGE.
* Trois tables Delta de quelques mégaoctets : `quarantine_urgence`, `silver_urgence` et `gold_urgence`.

## Étapes

### Argent du lot 1

1. Dans Copilot Chat, lancez l'invite `.github/prompts/f3-argent-merge.prompt.md` avec la commande `/f3-argent-merge`. Exigez les assertions avant le code de transformation.
2. Relisez la cellule de quarantaine et de dépersonnalisation proposée. Vérifiez : un seul `quarantine_reason` par ligne selon l'ordre de priorité de la skill, suppression de `note_saisie`, HMAC-SHA256 de `saisi_par`, échec explicite si le sel manque, aucun sel par défaut.
3. Ajoutez une cellule temporaire juste après la cellule de paramètres pour saisir le sel sans l'afficher.

    ```python
    from getpass import getpass

    pseudo_salt = getpass("Sel de pseudonymisation : ")
    ```

4. Exécutez la cellule de quarantaine et de dépersonnalisation, puis la cellule de test F2. Elle doit maintenant réussir.
5. Faites relire le notebook par l'agent `revue-donnees-sante` : « Relis `lab/depart/fabric/Preparation.Notebook/notebook-content.py` selon la skill deidentification-qualite. » L'agent ne modifie rien ; corrigez vous-même chaque écart retenu.

### Fusion du lot 2 et rejeu

1. Relisez la cellule de fusion proposée : grain (`visit_date`, `site_code`), mise à jour seulement si `row_version` est plus récente, insertion des clés nouvelles, aucune réécriture complète de la table.
2. Exécutez la fusion, puis la cellule de test F3 : 112 insertions et 20 mises à jour, argent complet de 2 912 lignes.
3. Exécutez une seconde fois la fusion du même lot 2 sur l'argent obtenu et affichez le couple insertions, mises à jour.

### Or et découpage temporel

1. Relisez la cellule de l'or : `lag1`, `lag7`, moyenne `mean_7d` des jours d-7 à d-1 calculée après décalage, `weekday` et `site_code`. Aucune valeur du jour d n'entre dans les variables.
2. Exécutez la cellule de l'or, puis sa cellule de test.
3. Comptez les exemples par ensemble : jours cibles 8-546 pour l'apprentissage, 547-637 pour la validation, 638-728 pour le test.
4. Localement, exécutez les tests de la chaîne de référence. Ils utilisent un sel de test fixé dans `tests/conftest.py`, jamais le sel de la journée.

    ```powershell
    python -m pytest tests/test_medaillon.py tests/test_depersonnalisation.py tests/test_variables.py -q
    ```

!!! success "Résultat attendu"

    Quarantaine de 60 lignes à motif principal unique ; argent du lot 1 de 2 800 lignes sans `note_saisie` et avec `saisi_par` pseudonymisé ; tests F2 et F3 verts ; fusion du lot 2 à 112 insertions et 20 mises à jour ; rejeu à 0 insertion et 0 mise à jour ; argent final de 2 912 lignes ; or de 2 884 exemples découpés en 2 156, 364 et 364 ; corrections des jours 696 à 700 en `row_version` 2 ; tests locaux verts.

!!! note "À valider en répétition (G11)"

    La saisie du sel par `getpass` dans un notebook Python Fabric, la prise en charge du MERGE Delta par `deltalake` et l'écriture des tables restent à confirmer. La solution de référence fusionne en pandas puis écrit en Delta ; le repli Spark SQL est le notebook `ArgentMergeSpark`.

## Contrôle négatif

1. Redémarrez la session, ne saisissez pas le sel, puis exécutez la cellule de quarantaine et de dépersonnalisation.
2. L'exécution doit échouer avec un message qui signale le sel de pseudonymisation absent. Aucun pseudonyme ne doit être calculé avec une valeur vide.
3. Le test local `test_depersonnalisation_refuse_sans_sel` prouve le même comportement pour la chaîne de référence.

## Dépannage

| Symptôme                                    | Remède                                                                                                                       |
|---------------------------------------------|------------------------------------------------------------------------------------------------------------------------------|
| Quarantaine différente de 60                | Vérifier l'ordre de priorité des motifs et la conservation de la première copie stricte                                      |
| Motif de fuite résiduel en argent           | Vérifier que `note_saisie` est supprimée, pas seulement vidée                                                                |
| Fusion à 132 insertions                     | Les clés comparées ne sont pas normalisées : comparer des dates converties, pas du texte                                     |
| Rejeu différent de 0 et 0                   | La condition sur `row_version` manque ou utilise `>=`                                                                        |
| MERGE non pris en charge en notebook Python | Repli : notebook `ArgentMergeSpark`, une session Spark par binôme regroupé (voir [Contingence](../animation/contingence.md)) |
| Or différent de 2 884                       | Les sept premiers jours doivent être exclus, faute de `lag7`                                                                 |

## Point de contrôle

L'argent final et la quarantaine sont dans `lab/solution/f3/` ; l'or de référence est dans `lab/solution/f4/gold_urgence.csv`. Les points de contrôle argent ont été produits avec un sel non consigné : les pseudonymes ne correspondent pas à ceux de votre sel.

## Nettoyage

* Supprimez la cellule temporaire du sel avant toute synchronisation du notebook avec Git, et vérifiez qu'aucune sortie de cellule ne contient le sel.
* Arrêtez la session du notebook, et la session Spark en cas de repli.
* Conservez les tables Delta : l'or sert au lab F4.
