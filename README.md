---
title: "Atelier GitHub Copilot : Fabric as code et ML classique"
description: Supports d'un atelier d'une journée en français sur GitHub Copilot, Fabric as code, la dépersonnalisation et l'apprentissage automatique classique.
---

## Présentation

Ce dépôt contient les supports de l'atelier 2 destiné à une organisation de santé. En une journée, les binômes publient un Lakehouse et un notebook par code, dépersonnalisent et nettoient un jeu de visites à l'urgence entièrement synthétique, puis entraînent un modèle classique dans Fabric et dans Azure Machine Learning.

Toutes les données sont générées. Aucune donnée réelle, aucun renseignement personnel et aucun identifiant d'environnement ne figurent dans ce dépôt.

## Site de l'atelier

Le site est construit avec MkDocs et Material, en français. La page d'accueil se trouve dans [docs/fr/index.md](docs/fr/index.md).

Pour construire le site localement :

```shell
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.txt
.venv/Scripts/mkdocs build --strict
```

La publication sur GitHub Pages n'est pas activée. Elle exige une inspection du dossier `site/` et une validation humaine.

## Contenu

* `docs/fr/` : pages publiables du site (agenda, préparation, gouvernance, glossaire, animation, évaluation).
* `animation/` : documents réservés à l'animation, hors du site publié.
