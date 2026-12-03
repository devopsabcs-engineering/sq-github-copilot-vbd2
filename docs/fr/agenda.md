---
title: Agenda
description: Agenda d'une journée de l'atelier 2, avec durées, formats, preuves attendues et règle de retard.
ms.date: 2026-12-03
ms.topic: reference
---

## Déroulement de la journée

Journée de 08 h 30 à 16 h 30 : 480 minutes de présence, dont 390 minutes pédagogiques, 60 minutes de dîner et deux pauses de 15 minutes.

| Horaire     | Durée  | Format                          | Séquence et preuve attendue                                                                                                                                                                                          |
|-------------|--------|---------------------------------|----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| 08:30-09:00 | 30 min | Théorie                         | Cas urgence synthétique, médaillon, résultat final ; dépersonnalisation et anonymisation (concepts, sans avis juridique) ; contrat de données ; contrôle de connexion.                                               |
| 09:00-09:45 | 45 min | Théorie 25 + démo 20            | Harness et vérification, agent par défaut sur notebook, skill `deidentification-qualite`, agent `revue-donnees-sante`, MCP Fabric en documentation (5 min au plus), notebook Python ou Spark.                        |
| 09:45-10:45 | 60 min | Démo 5 + lab F1 55              | `fabric-cicd` à version figée : Lakehouse et notebook Python, deux publications, identifiants inchangés ; démonstration du même script en pipeline fédéré.                                                           |
| 10:45-11:00 | 15 min | Pause                           | Pause.                                                                                                                                                                                                               |
| 11:00-12:00 | 60 min | Lab F2                          | Bronze du lot 1 (2 860 entrées), profilage, skill invoquée ; 30 fuites détectées ; tests rouges.                                                                                                                     |
| 12:00-13:00 | 60 min | Dîner                           | Dîner.                                                                                                                                                                                                               |
| 13:00-14:15 | 75 min | Démo 5 + lab F3 70              | Argent : 60 lignes en quarantaine, note libre supprimée, code opérateur pseudonymisé, tests verts ; lot 2 par MERGE (112 insertions, 20 mises à jour), rejeu sans effet ; or (2 884 exemples) et découpage temporel. |
| 14:15-14:30 | 15 min | Pause                           | Pause.                                                                                                                                                                                                               |
| 14:30-15:30 | 60 min | Démo 5 + lab F4 55              | Modèles de référence, Ridge et MLflow dans Fabric (20) ; job Azure ML par binôme (30), soumis au plus tard à 14:55 ; comparaison des MAE (5).                                                                        |
| 15:30-16:00 | 30 min | Démo 15 + lab F5 10 + théorie 5 | Modèle sémantique TMDL Direct Lake (10) et requête SQL (5) ; rejeu et preuves (10) ; limites (5).                                                                                                                    |
| 16:00-16:30 | 30 min | Lab F6 15 + synthèse 15         | Inventaire, annulation des jobs, nettoyage autorisé ; fiche « mon cas » 10 min ; quiz post et rétroaction.                                                                                                           |

## Arithmétique

* Minutes pédagogiques : 30 + 45 + 60 + 60 + 75 + 60 + 30 + 30 = 390.
* Pauses et dîner : 15 + 60 + 15 = 90.
* Présence : 390 + 90 = 480.

Ventilation des 390 minutes pédagogiques :

* Théorie et synthèse : 30 + 25 + 5 + 15 = 75.
* Démonstration : 20 + 5 + 5 + 5 + 15 = 50.
* Pratique : 55 + 60 + 70 + 55 + 10 + 15 = 265.
* Total : 75 + 50 + 265 = 390.

## Bloc F4

Le bloc F4 dure 60 minutes : 5 de démonstration + 20 dans Fabric + 30 dans Azure ML + 5 de comparaison = 60.

Le job Azure ML est soumis au plus tard à 14:55. S'il n'est pas à l'état Running 10 minutes après sa soumission, le binôme examine l'exécution préparée, étiquetée « préexécutée ». L'objectif « job Azure ML soumis et terminé » est alors marqué non validé.

## Règle de retard

* Retirer d'abord la démonstration MCP, puis la requête SQL.
* Ne jamais retirer les tests de dépersonnalisation ni le nettoyage.
* Ne jamais déclarer validé un objectif sauté ; un point de contrôle permet de continuer, il ne prouve pas la manipulation.

## Option de huit heures pédagogiques

Si huit heures pédagogiques effectives sont exigées, la journée va de 08 h 00 à 17 h 30 avec les mêmes pauses. Le contenu ne s'allonge pas implicitement : cette option est soumise à une décision écrite du commanditaire à J-30 (point G1, voir [Points go/no-go](animation/go-no-go.md)).

## Taille du groupe

Proposition à ratifier en G1 : 16 participants au maximum, soit 8 binômes, avec un animateur et un assistant technique par tranche de 8 personnes. Au-delà, dupliquer la session plutôt qu'agrandir la salle.
