---
title: Storyboard du deck données
description: Équivalent HTML des 24 diapositives du deck de l'atelier données, avec objectifs, notes et transitions
ms.date: 2026-12-03
ms.topic: reference
keywords:
  - storyboard
  - diapositives
  - animation
estimated_reading_time: 12
---

<!-- Fichier généré par scripts/deck/build-deck.mjs : modifier la structure de données du script, puis régénérer. -->

## Utilisation

Ce storyboard est l'équivalent accessible du deck [atelier-donnees-fr.pptx](../assets/supports/atelier-donnees-fr.pptx). Il compte 24 diapositives réparties dans les créneaux de théorie, de démonstration et d'introduction des labs ; les diapositives n'ajoutent aucun temps à l'[agenda](../agenda.md). Les commandes complètes figurent dans les [guides de labs](../labs/index.md).

| Créneau | Diapositives |
|---------|--------------|
| 08:30   | 01-04        |
| 09:00   | 05-10        |
| 09:45   | 11-12        |
| 11:00   | 13-14        |
| 13:00   | 15-17        |
| 14:30   | 18-20        |
| 15:30   | 21-22        |
| 16:00   | 23-24        |

## Créneau 08:30

### Diapositive 01 : Résultats du jour

* Objectif : Annoncer ce que chaque binôme aura prouvé à 16:30.
* Contenu :
    * Lakehouse et notebook publiés deux fois par code, identifiants inchangés
    * Médaillon bronze, argent et or sans fuite, tests verts
    * Ridge comparé à deux références, MLflow et job Azure ML
    * Copilot propose ; des tests et une personne décident

Notes : Présenter la journée par les preuves attendues, pas par les outils. Faire vérifier la connexion Copilot et l'accès au workspace de chaque binôme pendant cette diapositive.

Transition : Voyons le cas sur lequel nous allons travailler.

### Diapositive 02 : Cas urgence synthétique et cas d'usage santé

* Objectif : Situer le cas, son usage et ses limites dans une organisation de santé.
* Contenu :
    * Visites quotidiennes à l'urgence, 4 sites fictifs S01 à S04, 728 jours
    * Prévoir visites_total du jour d avec l'information de la fin du jour d-1
    * Usage visé : planifier des effectifs, jamais décider pour un patient
    * Données entièrement générées, graine fixe 20261203

Notes : Insister sur l'usage de planification. Aucun dossier patient, aucun texte libre réel, aucun code d'établissement réel.

Transition : Ces données traversent trois couches.

### Diapositive 03 : Architecture médaillon et contrat de données

* Objectif : Comprendre les trois couches et les comptes attendus à chacune.
* Contenu :
    * Bronze brut : lot 1 de 2 860 entrées, lot 2 de 132
    * Quarantaine de 60 lignes, un motif principal par ligne
    * Lot 2 fusionné par MERGE : 112 insertions, 20 mises à jour
    * Or découpé dans le temps : 2 156, 364 et 364 exemples

```mermaid
flowchart LR
    n0["Bronze : 2 992 entrées"]
    n0 --> n1["Argent : 2 912 lignes"]
    n1 --> n2["Or : 2 884 exemples"]
    n2 --> n3["Fabric et Azure ML"]
```

Description du schéma : Le bronze de 2 992 entrées devient un argent nettoyé et dépersonnalisé de 2 912 lignes, puis un or de 2 884 exemples utilisé par Fabric et Azure ML.

Notes : Les comptes viennent du contrat versionné dans src/urgence_synth/contrat.py et sont observés localement avec pytest, pas encore dans Fabric.

Transition : Avant de toucher aux données, posons les règles de dépersonnalisation.

### Diapositive 04 : Dépersonnalisation, anonymisation et IA responsable

* Objectif : Distinguer les gestes du lab d'une anonymisation réglementaire.
* Contenu :
    * Note libre supprimée, code opérateur pseudonymisé par HMAC-SHA256
    * Sel fourni à l'exécution, jamais versionné ni journalisé
    * Pas une anonymisation au sens du cadre québécois
    * Aucune donnée réelle dans Copilot ; limites du modèle annoncées

Notes : Aucun avis juridique. L'anonymisation exige notamment une analyse des risques de réidentification et la supervision d'une personne compétente. Renvoyer à la page Gouvernance.

Transition : Voyons maintenant comment Copilot travaille sur un notebook.

## Créneau 09:00

### Diapositive 05 : Harness et agent sur notebook

* Objectif : Savoir avec quel harness l'agent modifie un notebook Fabric.
* Contenu :
    * Session Local de Copilot dans VS Code, vérifiée en G3
    * Agent par défaut sur notebook-content.py
    * Plan B : édition du fichier et exécution dans le portail
    * Vérifier par les tests, pas par l'aisance de l'agent

Notes : Le harness Local est déprécié, avec un retrait annoncé en février 2027. Si G3 échoue, l'objectif agent sur notebook est marqué non validé.

Transition : Les consignes du dépôt guident chaque demande.

### Diapositive 06 : Instructions et fichiers d'invite

* Objectif : Lancer une invite de lab identique pour tous les binômes.
* Contenu :
    * Instructions du dépôt : langue, données fictives, interdits
    * Une invite versionnée par lab de données : F2, F3 et F4

```text
.github/copilot-instructions.md
.github/prompts/f2-profilage.prompt.md
.github/prompts/f3-argent-merge.prompt.md
.github/prompts/f4-entrainement.prompt.md
```

Notes : Ouvrir une invite et montrer ses exigences. Les instructions guident l'assistant ; elles ne remplacent pas un contrôle d'accès.

Transition : Les invites s'appuient sur une skill métier.

### Diapositive 07 : Skill deidentification-qualite

* Objectif : Savoir ce que la skill apporte et quand elle est chargée.
* Contenu :
    * Catalogue de motifs fictifs : Fictif, TEST-######, @example.org
    * Ordre de priorité de la quarantaine et règles du sel
    * Tests attendus pour l'argent, l'or et le rejeu

```text
.github/skills/deidentification-qualite/SKILL.md
```

Notes : Le catalogue de motifs est validé par la personne responsable de la protection des renseignements (G10).

Transition : Un second agent relit le code sans rien modifier.

### Diapositive 08 : Agent de revue revue-donnees-sante

* Objectif : Distinguer l'agent qui écrit de l'agent qui relit.
* Contenu :
    * Lecture seule : aucun fichier modifié, aucune cellule exécutée
    * Écarts décrits par fichier, ligne et colonne, jamais par valeur
    * Une consigne n'est pas une frontière : l'absence d'outils l'est

```text
.github/agents/revue-donnees-sante.agent.md
```

Notes : La restriction d'outils est déclarative ; elle reste à vérifier sur la version figée de VS Code (G3).

Transition : Un serveur MCP peut aussi fournir du contexte officiel.

### Diapositive 09 : MCP Fabric en documentation

* Objectif : Montrer un serveur MCP sans identité ni accès à un workspace.
* Contenu :
    * Paquet épinglé @microsoft/fabric-mcp@1.9.0, espace docs seulement
    * Aucun outil de création, de suppression ni d'exécution
    * Première démonstration retirée en cas de retard

```text
.mcp.json
```

Notes : Cinq minutes au plus. Vérifications G3 et G8 préalables ; repli sur la documentation officielle dans le navigateur.

Transition : Reste à choisir le moteur d'exécution du notebook.

### Diapositive 10 : Notebook Python ou Spark

* Objectif : Justifier le notebook Python sans Spark pour le tronc commun.
* Contenu :
    * Notebook Python à 2 vCores pour tous les binômes
    * Spark réservé au repli du MERGE : notebook ArgentMergeSpark
    * Au-delà de la capacité, les sessions interactives échouent en 430
    * Aucun item Environment ; %pip seulement en extension

Notes : La concurrence de 16 sessions Python et d'une session Spark est vérifiée en G6. La démonstration de 20 minutes du bloc se termine ici.

Transition : À vous de publier le Lakehouse et le notebook par code.

## Créneau 09:45

### Diapositive 11 : Lab F1 : fabric-cicd et deux publications

* Objectif : Publier les définitions deux fois et prouver des identifiants inchangés.
* Contenu :
    * Un Lakehouse et un notebook Python, identité Azure CLI
    * Seconde publication : aucun doublon, mêmes identifiants
    * Publier ne charge ni table ni fichier

```text
az login
python deploy/deploy.py --repository-directory lab/depart/fabric --workspace-id <workspace-du-binôme>
```

Notes : Durée 55 minutes. Version de fabric-cicd figée à J-14. Jamais unpublish_all_orphan_items. Point de contrôle : lab/solution/f1 et le dossier fabric.

Transition : Le même script tourne aussi dans un pipeline.

### Diapositive 12 : Démonstration : pipeline fédéré

* Objectif : Montrer le même script exécuté sans secret dans Azure DevOps.
* Contenu :
    * Pipeline pipelines/fabric-deploy.yml, déclenchement manuel
    * Tâche AzureCLI@2 et fédération d'identité
    * Paramètre locataire des principaux de service activé (G6)

```mermaid
flowchart LR
    n0["Pipeline Azure DevOps"]
    n0 --> n1["AzureCLI@2"]
    n1 --> n2["Fédération d'identité"]
    n2 --> n3["fabric-cicd"]
    n3 --> n4["Workspace de démonstration"]
```

Description du schéma : Le pipeline Azure DevOps lance la tâche AzureCLI@2, qui s'authentifie par fédération d'identité, puis exécute fabric-cicd vers le workspace de démonstration.

Notes : Démonstration de 5 minutes, avant le lab F1. Plan B : démonstration enregistrée (G4).

Transition : Après la pause, chargeons le bronze.

## Créneau 11:00

### Diapositive 13 : Lab F2 : bronze et profilage

* Objectif : Charger le bronze sans le transformer et le profiler par agrégats.
* Contenu :
    * CSV du point de contrôle f1 téléversés dans Files/urgence
    * Empreintes SHA-256 comparées à data/provenance.md
    * Invite /f2-profilage : comptes et agrégats seulement

Notes : Durée 60 minutes. Le téléversement par l'interface ou l'explorateur OneLake est à valider en répétition (G11).

Transition : Le profilage révèle des fuites et des défauts.

### Diapositive 14 : Fuites détectées et tests rouges

* Objectif : Lire des tests rouges comme la preuve du travail restant.
* Contenu :
    * 30 lignes avec fuite : 10 Fictif, 10 TEST-######, 10 @example.org
    * 60 défauts : dates, sites, visites négatives, admissions, copies
    * Cellule de test F2 en échec : note_saisie encore présente
    * Jamais de ligne ni de note affichée, même générée

Notes : Le test local test_depart_echoue_sur_le_bronze prouve que les cellules de test du départ échouent sur le bronze.

Transition : Après le dîner, corrigeons ces écarts.

## Créneau 13:00

### Diapositive 15 : Lab F3 : argent et quarantaine

* Objectif : Écrire les assertions avant les transformations et les rendre vertes.
* Contenu :
    * Quarantaine de 60 lignes, motif principal selon la priorité
    * note_saisie supprimée, saisi_par pseudonymisé avec le sel du jour
    * Argent du lot 1 : 2 800 lignes, tests verts
    * Relecture par l'agent revue-donnees-sante

Notes : Durée 70 minutes après 5 minutes de démonstration. Le sel est communiqué oralement et saisi sans affichage.

Transition : Le lot 2 arrive avec des corrections.

### Diapositive 16 : MERGE du lot 2 et rejeu sans effet

* Objectif : Fusionner un lot incrémental et prouver l'idempotence.
* Contenu :
    * Grain jour et site, mise à jour si row_version est plus récente
    * 112 insertions et 20 mises à jour, argent final de 2 912 lignes
    * Rejeu du même lot : 0 insertion, 0 mise à jour
    * Repli Spark SQL : notebook ArgentMergeSpark

Notes : La prise en charge du MERGE par deltalake dans un notebook Python reste à confirmer (G11). Ne jamais réécrire la table complète.

Transition : L'argent final alimente l'or.

### Diapositive 17 : Or et découpage temporel

* Objectif : Construire des exemples sans fuite de cible.
* Contenu :
    * lag1, lag7, moyenne d-7 à d-1 après décalage, jour de semaine, site
    * 2 884 exemples : 7 premiers jours exclus faute de lag7
    * Jours 8-546, 547-637, 638-728 : 2 156, 364 et 364
    * Corrections du lot 2 dans le test, en row_version 2

Notes : Jamais de découpage aléatoire. Les tests test_variables vérifient l'absence de fuite de cible.

Transition : Après la pause, entraînons un modèle.

## Créneau 14:30

### Diapositive 18 : Lab F4 : références et MAE

* Objectif : Comparer un modèle classique à deux références simples.
* Contenu :
    * Références : la veille et le même jour de la semaine précédente
    * Ridge avec prétraitement ajusté sur l'apprentissage seulement
    * MAE en visites, globale et par site ; test évalué une seule fois
    * Aucune amélioration garantie : un échec reste un résultat

Notes : Durée 55 minutes : 20 dans Fabric, 30 dans Azure ML, 5 de comparaison. MAE de validation observées localement : 12,2 ; 7,2 ; 5,95.

Transition : Chaque exécution doit laisser une trace.

### Diapositive 19 : MLflow dans Fabric

* Objectif : Journaliser explicitement une expérience reproductible.
* Contenu :
    * Journalisation automatique désactivée
    * Code, empreinte de l'entrée, découpage, paramètres et métriques
    * Aucune donnée journalisée comme artefact

```text
mlflow.autolog(disable=True)
with mlflow.start_run():
    mlflow.log_params(...)
    mlflow.log_metric(...)
```

Notes : Invite /f4-entrainement. La présence de scikit-learn et de MLflow dans le notebook Python reste à vérifier (G11).

Transition : Le même script part maintenant dans Azure ML.

### Diapositive 20 : Job Azure ML et MLOps

* Objectif : Soumettre le même entraînement et situer la suite MLOps.
* Contenu :
    * Command job CLI v2, serverless, identité de l'utilisateur
    * Entrée gold_urgence:1, environnement à version figée (G7)
    * Soumis au plus tard à 14:55 ; bascule si non Running après 10 minutes
    * Suite MLOps hors périmètre : registre, déploiement, surveillance

```text
az ml job create --file azureml/job.yml --resource-group <groupe> --workspace-name <espace>
```

Notes : Exécution préparée étiquetée « préexécutée » en cas de bascule ; l'objectif job est alors non validé. Aucun point de terminaison ni registre.

Transition : Voyons comment l'or se consomme.

## Créneau 15:30

### Diapositive 21 : Modèle sémantique TMDL et requête SQL

* Objectif : Montrer la consommation de l'or en lecture seule.
* Contenu :
    * Modèle TMDL en Direct Lake, publié par fabric-cicd
    * Requête sur le point de terminaison SQL du Lakehouse

```text
SELECT site_code, COUNT_BIG(*) AS jours, SUM(target) AS visites
FROM dbo.gold_urgence
GROUP BY site_code
ORDER BY site_code;
```

Notes : Démonstration de 15 minutes : 10 pour le modèle, 5 pour la requête. Ni Fabric SQL Database ni application CRUD (G9).

Transition : Prouvons maintenant que tout se rejoue.

### Diapositive 22 : Rejeu, preuves et limites

* Objectif : Rassembler des preuves vérifiables et nommer les limites.
* Contenu :
    * Lab F5 : rejeu à 0 et 0, suite pytest verte
    * Preuves consignées sans valeur de données
    * Limites : données synthétiques, modèle simple, aucune anonymisation
    * Un point de contrôle ne valide pas un objectif sauté

Notes : Lab de 10 minutes puis 5 minutes sur les limites. Ne rien promettre sur la performance en production.

Transition : Il reste à nettoyer.

## Créneau 16:00

### Diapositive 23 : Nettoyage et coûts

* Objectif : Arrêter ce qui consomme et laisser le reste à l'organisateur.
* Contenu :
    * Jobs Azure ML actifs annulés, jamais supprimés
    * Sessions de notebook arrêtées, inventaire consigné
    * Workspaces supprimés le lendemain par l'organisateur

Notes : Lab F6 de 15 minutes. Un Contributor ne peut pas supprimer le workspace ; ne jamais élever les droits pour terminer.

Transition : Terminons par votre propre cas.

### Diapositive 24 : Fiche « mon cas », quiz et rétroaction

* Objectif : Ancrer l'apprentissage dans un cas réel et mesurer la progression.
* Contenu :
    * Fiche « mon cas » : 10 minutes, sans donnée réelle
    * Quiz post-atelier
    * Rétroaction sur la journée

Notes : Rappeler qu'aucun objectif sauté n'est déclaré validé. Distribuer les liens d'évaluation.

Transition : Fin de la journée.
