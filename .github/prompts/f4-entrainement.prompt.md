---
description: "Lab F4 : entraîner les modèles de référence et un pipeline Ridge sur l'or, avec découpage temporel et journalisation MLflow explicite"
agent: agent
argument-hint: "[notebook=lab/depart/fabric/Preparation.Notebook/notebook-content.py] [script=azureml/src/train.py]"
---

# F4 : Entraînement

## Inputs

* ${input:notebook:lab/depart/fabric/Preparation.Notebook/notebook-content.py}: (Optionnel, par défaut le notebook de départ) Notebook Fabric qui contient la section d'entraînement.
* ${input:script:azureml/src/train.py}: (Optionnel, par défaut le script du job Azure ML) Script réutilisé par le command job.

## Consigne

Avec la skill deidentification-qualite, complète la section d'entraînement de ${input:notebook:lab/depart/fabric/Preparation.Notebook/notebook-content.py} et vérifie que ${input:script:azureml/src/train.py} applique la même logique.
N'exécute aucune cellule et ne soumets aucun job. Liste les hypothèses et les contrôles restant à exécuter.

## Exigences

* Lire seulement l'or ; découpage temporel 8-546, 547-637, 638-728 ; aucun découpage aléatoire ni mélange.
* Deux modèles de référence : veille et même jour de la semaine précédente.
* Pipeline scikit-learn : prétraitement ajusté sur l'apprentissage seulement, puis Ridge ; choix d'hyperparamètre borné sur la validation ; test évalué une seule fois après gel.
* Mesurer la MAE globale et par site, en visites ; ne promettre aucune amélioration.
* MLflow : désactiver la journalisation automatique ; journaliser explicitement la version du code, l'empreinte de l'entrée, le découpage, les paramètres et les métriques ; aucune donnée journalisée comme artefact.
* Azure ML : ne pas modifier `azureml/job.yml` ; la soumission du command job reste une commande lancée par une personne.

---

Commence par lire la skill deidentification-qualite et le contrat de données, puis propose les cellules d'entraînement.
