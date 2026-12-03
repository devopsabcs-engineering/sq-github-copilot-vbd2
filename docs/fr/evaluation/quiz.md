---
title: Quiz
description: Quiz de 8 questions à choix multiples, passé avant et après l'atelier 2.
ms.date: 2026-12-03
ms.topic: reference
---

## Consignes

Le même quiz est passé avant la journée (avec la prélecture) et à la fin de la journée. Une seule réponse est correcte par question. Le corrigé est conservé par l'animation.

## Questions

### Question 1 : instructions de dépôt

Quel fichier impose à Copilot de répondre en français du Québec dans tout le dépôt ?

* A. `README.md`
* B. `.github/copilot-instructions.md`
* C. `mkdocs.yml`
* D. `.gitignore`

### Question 2 : agents et skills

Quelle affirmation décrit le mieux la différence entre un agent personnalisé et une skill ?

* A. Une skill exécute toujours des commandes ; un agent ne fait que lire.
* B. Un agent définit un rôle et ses outils autorisés ; une skill regroupe des connaissances et des règles réutilisables chargées au besoin.
* C. Les deux sont identiques ; seul le nom de fichier change.
* D. Une skill remplace les tests automatisés.

### Question 3 : MCP Fabric

Pourquoi le serveur MCP Fabric est-il limité à la documentation pendant l'atelier ?

* A. Il ne fonctionne qu'en anglais.
* B. Certains espaces d'outils peuvent modifier ou supprimer des éléments, ce qui n'a pas sa place dans un lab sans contrôle.
* C. Il exige une capacité F2.
* D. Il remplace `fabric-cicd`.

### Question 4 : fichiers d'invite

À quoi sert un fichier d'invite versionné dans `.github/prompts/` ?

* A. Stocker les secrets du lab.
* B. Rendre une consigne de lab reproductible et révisable comme du code.
* C. Désactiver Copilot pour un dossier.
* D. Publier le site.

### Question 5 : fabric-cicd

Qu'est-ce que la deuxième publication du Lakehouse et du notebook doit prouver ?

* A. Que les données ont été chargées dans les tables.
* B. Que les éléments existent toujours en un seul exemplaire et que leurs identifiants n'ont pas changé.
* C. Que le notebook s'est exécuté.
* D. Que le workspace a été supprimé.

### Question 6 : médaillon et MERGE

Après le MERGE du lot 2, que doit produire un rejeu du même lot ?

* A. 132 nouvelles insertions.
* B. Un doublon de chaque ligne.
* C. Aucune insertion et aucune mise à jour.
* D. La suppression de la couche argent.

### Question 7 : dépersonnalisation

Retirer la note libre et pseudonymiser le code opérateur par hachage salé suffit-il à anonymiser un jeu de données au sens du cadre québécois ?

* A. Oui, dès que le sel est secret.
* B. Oui, si les données sont agrégées par jour.
* C. Non : l'anonymisation exige notamment une analyse des risques de réidentification et la supervision d'une personne compétente.
* D. Non, car il faut utiliser Presidio.

### Question 8 : évaluation du modèle

Pourquoi évaluer le modèle sur une fenêtre future plutôt que par découpage aléatoire ?

* A. Pour accélérer l'entraînement.
* B. Pour reproduire l'usage réel, où seule l'information disponible la veille est connue, et éviter une fuite de cible.
* C. Parce qu'Azure ML refuse le découpage aléatoire.
* D. Pour obtenir une MAE plus faible.
