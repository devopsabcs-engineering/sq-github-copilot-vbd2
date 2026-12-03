---
title: "Lab F2 : bronze et profilage"
description: Charger le bronze du lot 1 dans le Lakehouse, vérifier ses empreintes, profiler les défauts et les fuites avec la skill de dépersonnalisation, puis constater des tests rouges
ms.date: 2026-12-03
ms.topic: tutorial
keywords:
  - bronze
  - profilage
  - fuites
  - skill
estimated_reading_time: 10
---

## En bref

* Durée : 60 minutes
* Créneau : 11:00-12:00
* Objectif : le participant sait charger un jeu brut sans le transformer, en vérifier l'intégrité, faire générer par Copilot un profilage qui n'affiche que des agrégats, et lire des tests rouges comme une preuve que le travail reste à faire.

## Prérequis

* Lab F1 terminé : Lakehouse `Urgence` et notebook `Preparation` publiés dans le workspace du binôme.
* Fichiers `lab/solution/f1/bronze_lot1.csv` et `lab/solution/f1/bronze_lot2.csv` dans le clone du dépôt.
* Harness Copilot vérifié (G3) ; sinon, plan B : édition de `lab/depart/fabric/Preparation.Notebook/notebook-content.py` dans VS Code et exécution depuis le portail.

## Permissions

* Fabric : rôle Contributor sur le workspace du binôme, pour écrire dans `Files/` et exécuter le notebook.
* Aucun droit Azure supplémentaire.

## Coûts

* Une session de notebook Python (2 vCores) par binôme sur la capacité partagée. Arrêtez la session en fin de lab.
* Deux fichiers CSV de quelques centaines de kilooctets dans OneLake.

## Étapes

1. Vérifiez localement les empreintes du bronze et comparez-les aux valeurs de `data/provenance.md`.

    ```powershell
    Get-FileHash lab/solution/f1/bronze_lot1.csv, lab/solution/f1/bronze_lot2.csv -Algorithm SHA256 | Format-Table Hash, Path
    ```

2. Dans le portail Fabric, ouvrez le Lakehouse `Urgence`, créez le dossier `urgence` sous `Files`, puis téléversez les deux fichiers sans les modifier. L'explorateur OneLake pour Windows est une solution de rechange équivalente. Le notebook lit le bronze dans `Files/urgence/`, valeur par défaut du paramètre `files_root`.
3. Ouvrez le notebook `Preparation` et exécutez les cellules jusqu'à la section « Bronze ». La cellule de lecture affiche `2860 132`.
4. Vérifiez les empreintes dans Fabric en ajoutant temporairement la cellule suivante après la lecture du bronze, puis comparez au résultat de l'étape 1 sans tenir compte de la casse.

    ```python
    import hashlib

    for name in ("bronze_lot1.csv", "bronze_lot2.csv"):
        with open(f"{files_root}/{name}", "rb") as handle:
            print(name, hashlib.sha256(handle.read()).hexdigest())
    ```

5. Dans Copilot Chat, lancez l'invite `.github/prompts/f2-profilage.prompt.md` avec la commande `/f2-profilage`. L'invite charge la skill `deidentification-qualite` ; vérifiez dans la réponse que la skill est citée.
6. Relisez les cellules proposées avant de les accepter. Refusez toute cellule qui affiche des lignes, des notes ou un échantillon, même de données générées.
7. Exécutez la cellule de profilage. Elle compte les entrées, les valeurs manquantes, la plage de dates, les sites distincts, les valeurs négatives, les admissions supérieures aux visites et les copies strictes.
8. Exécutez la cellule de comptage des fuites, qui remplit `leak_counts` à partir de `LEAK_PATTERNS`.
9. Exécutez la cellule de test F2 : elle doit échouer, car l'argent est encore égal au bronze.
10. Localement, confirmez que le notebook de départ échoue sur le bronze, comme prévu par les tests du dépôt.

    ```powershell
    python -m pytest tests/test_notebooks.py -k depart_echoue -q
    ```

!!! success "Résultat attendu"

    Empreintes identiques à `data/provenance.md` ; 2 860 entrées dans le lot 1 et 132 dans le lot 2 ; 60 défauts répartis en 10 dates invalides, 10 sites inconnus, 10 visites négatives, 10 admissions supérieures aux visites et 20 copies strictes ; `leak_counts` égal à 10 `fictif_name`, 10 `fake_test_id`, 10 `example_email` et 30 lignes avec fuite ; cellule de test F2 en échec ; test local `test_depart_echoue_sur_le_bronze` réussi.

!!! note "À valider en répétition (G11)"

    Le téléversement par l'interface ou par l'explorateur OneLake, la lecture depuis `/lakehouse/default/Files/urgence` dans un notebook Python et l'égalité des empreintes après téléversement restent à confirmer dans Fabric.

## Contrôle négatif

1. Exécutez la cellule de test F2 sans avoir complété la quarantaine ni la dépersonnalisation.
2. Elle doit échouer avec le message « La colonne note_saisie est encore présente. » : la note libre du bronze n'a pas été supprimée.
3. Ne corrigez rien à ce stade ; la correction est l'objet du lab F3.

## Dépannage

| Symptôme                                   | Remède                                                                                                     |
|--------------------------------------------|------------------------------------------------------------------------------------------------------------|
| `FileNotFoundError` à la lecture du bronze | Vérifier le dossier `Files/urgence/` et le Lakehouse par défaut du notebook                                |
| Empreinte différente                       | Retéléverser le fichier sans l'ouvrir dans un tableur ; vérifier les fins de ligne LF du clone             |
| Erreur 430 au démarrage de la session      | Capacité saturée : attendre et réessayer ; prévenir l'animation (G6)                                       |
| L'agent propose d'afficher des lignes      | Refuser la cellule ; demander uniquement des comptes et des agrégats                                       |
| Harness Local indisponible                 | Plan B : éditer `notebook-content.py` dans VS Code et exécuter dans le portail ; objectif agent non validé |

## Point de contrôle

Le bronze de référence est dans `lab/solution/f1/`. L'argent du lot 1 et la quarantaine attendus à la fin du travail de dépersonnalisation sont dans `lab/solution/f2/` ; ils ne sont distribués qu'en cas de retard de plus de 15 minutes.

## Nettoyage

* Supprimez la cellule temporaire de vérification des empreintes avant toute synchronisation du notebook avec Git.
* Arrêtez la session du notebook.
* Conservez les fichiers de `Files/urgence/` : ils servent au lab F3.
