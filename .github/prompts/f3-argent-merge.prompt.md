---
description: "Lab F3 : construire l'argent (quarantaine, dépersonnalisation), fusionner le lot 2 par MERGE et produire l'or"
agent: agent
argument-hint: "[notebook=lab/depart/fabric/Preparation.Notebook/notebook-content.py]"
---

# F3 : Argent, MERGE et or

## Inputs

* ${input:notebook:lab/depart/fabric/Preparation.Notebook/notebook-content.py}: (Optionnel, par défaut le notebook de départ) Notebook Fabric à compléter.

## Consigne

Avec la skill deidentification-qualite, complète les cellules d'argent, de fusion du lot 2 et d'or dans ${input:notebook:lab/depart/fabric/Preparation.Notebook/notebook-content.py}.
Écris d'abord les assertions, puis les transformations. N'exécute aucune cellule. Liste les hypothèses et les contrôles restant à exécuter.

## Exigences

* Quarantaine : un seul `quarantine_reason` par ligne, selon l'ordre de priorité de la skill ; 60 lignes attendues.
* Dépersonnalisation : supprimer `note_saisie` ; pseudonymiser `saisi_par` par HMAC-SHA256 avec un sel lu dans un paramètre d'exécution ; échouer si le sel manque ; aucun sel par défaut.
* Fusion du lot 2 par MERGE Delta au grain (`visit_date`, `site_code`), conditionnée sur `row_version` ; attendus 112 insertions et 20 mises à jour, puis 0 et 0 au rejeu.
* Or : variables `lag1`, `lag7`, moyenne d-7 à d-1 après décalage, jour de la semaine et site ; 2 884 exemples ; découpage temporel 2 156/364/364.
* Assertions : 0 motif résiduel en argent et en or, absence de `note_saisie`, absence du motif interdit, cibles des jours 696 à 700 en `row_version` 2.
* Si le MERGE delta-rs n'est pas pris en charge, l'indiquer et renvoyer au notebook de repli `ArgentMergeSpark` ; ne pas réécrire la table complète.

---

Commence par lire la skill deidentification-qualite et le contrat de données, puis propose les assertions avant le code.
