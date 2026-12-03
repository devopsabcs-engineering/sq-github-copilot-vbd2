---
description: "Lab F2 : profiler le bronze du lot 1, détecter les fuites et écrire les assertions qui échouent"
agent: agent
argument-hint: "[notebook=lab/depart/fabric/Preparation.Notebook/notebook-content.py]"
---

# F2 : Profilage du bronze

## Inputs

* ${input:notebook:lab/depart/fabric/Preparation.Notebook/notebook-content.py}: (Optionnel, par défaut le notebook de départ) Notebook Fabric à compléter.

## Consigne

Avec la skill deidentification-qualite, complète les cellules `# À COMPLÉTER` de profilage dans ${input:notebook:lab/depart/fabric/Preparation.Notebook/notebook-content.py}.
N'exécute aucune cellule. Liste les hypothèses et les contrôles restant à exécuter.

## Exigences

* Profiler le bronze du lot 1 : nombre d'entrées, valeurs manquantes, plages de dates, sites distincts, valeurs négatives, admissions supérieures aux visites, copies strictes.
* Compter les fuites de `note_saisie` par code du catalogue (`fake_test_id`, `example_email`, `fictif_name`) sans afficher le contenu des notes.
* Écrire les assertions du contrat (2 860 entrées, 60 défauts, 30 fuites, 0 motif interdit) ; celles de l'argent doivent échouer sur le bronze.
* N'afficher que des comptes et des agrégats, jamais des lignes de données.
* Rester dans un notebook Python sans Spark ; n'ajouter aucune dépendance ni item Environment.

---

Commence par lire la skill deidentification-qualite et le contrat de données, puis propose les cellules.
