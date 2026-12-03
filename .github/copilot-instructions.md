# Instructions du dépôt

Ces consignes s'appliquent à toute demande faite à Copilot dans ce dépôt d'atelier données. Elles guident le comportement de l'assistant ; elles ne remplacent ni un contrôle d'accès, ni une politique de branche, ni une approbation humaine.

## Langue et conventions

* Répondre en français du Québec, sur un ton clair et professionnel.
* Écrire les identifiants de code en anglais : variables, fonctions, colonnes ajoutées, tables, fichiers et étapes de pipeline. Les colonnes du contrat de données gardent leur nom d'origine.
* Désigner le client uniquement comme « organisation de santé ». Ne jamais inventer ni reprendre un nom de client, de personne, d'espace de travail, d'abonnement, de locataire ou de ressource réelle.
* Utiliser des espaces pour l'indentation, jamais de tabulation, en Python, en YAML et en Markdown.

## Données et confidentialité

* Ne jamais coller, demander ni reproduire une donnée de patient, un extrait de table réelle, un jeton, une clé, une chaîne de connexion ou un identifiant d'environnement.
* Travailler seulement avec les données générées du dépôt : identifiants fictifs `TEST-######`, courriels `@example.org`, noms préfixés « Fictif », sites fictifs `S01` à `S04`.
* Ne jamais produire un identifiant formé de 4 lettres suivies de 8 chiffres, même à titre d'exemple : ce format peut ressembler à un identifiant réel.
* Le sel de pseudonymisation est un paramètre fourni à l'exécution ; ne jamais l'écrire dans le code, un notebook, un fichier de configuration ou un artefact.
* Signaler toute valeur qui ressemble à un secret ou à un identifiant d'environnement et proposer de la remplacer par un paramètre.
* Rappeler, quand la question se pose, que les gestes du lab ne constituent pas une anonymisation au sens du règlement québécois ; voir la skill `deidentification-qualite`.

## Tests et exécution

* Écrire ou mettre à jour les assertions et les tests avant le code de transformation ; une transformation sans test n'est pas terminée.
* Ne jamais lancer de cellule, de notebook, de job Fabric, de job Azure ML ni de publication fabric-cicd sans demande humaine explicite dans la conversation.
* Ne jamais utiliser les espaces `core`, `jobs`, `onelake` ou `datafactory` du serveur MCP Fabric ; seul l'espace documentation est permis.
* Évaluer un modèle sur une fenêtre temporelle future, jamais par découpage aléatoire ; aucune variable explicative ne lit le jour cible ni un jour futur.

## Forme des réponses

* Terminer chaque proposition de code par la liste des hypothèses retenues.
* Lister les contrôles non exécutés (par exemple `pytest`, assertions du notebook, publication, job) au lieu de prétendre qu'ils ont réussi.
* Citer la source de chaque version de bibliothèque ou d'environnement (fichier de dépendances, documentation balisée ou outil MCP de documentation).
