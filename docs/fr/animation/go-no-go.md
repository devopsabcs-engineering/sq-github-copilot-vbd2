---
title: Points go/no-go
description: Points de décision datés G1 à G11 de l'atelier 2, avec responsable, échéance, critère et plan B.
ms.date: 2026-12-03
ms.topic: reference
---

## Règle de décision

Chaque point est tranché à son échéance par écrit. Un point non atteint active son plan B. Un objectif que le plan B ne permet pas d'atteindre est déclaré « non validé », jamais simulé. Les échéances sont relatives à la date de l'atelier (J).

## Tableau des points

| Point | Responsable                                     | Échéance     | Contrôle                                                                                                                                                         | Critère go                                                                 | Plan B si no-go                                                                                        |
|-------|-------------------------------------------------|--------------|------------------------------------------------------------------------------------------------------------------------------------------------------------------|----------------------------------------------------------------------------|--------------------------------------------------------------------------------------------------------|
| G1    | Commanditaire et animation                      | J-30         | Sens des 8 h, date réelle, taille du groupe, binômes                                                                                                             | Décision écrite                                                            | Report de la production des supports                                                                   |
| G2    | Administration Copilot                          | J-14         | Licences Copilot Business ou Enterprise, politiques nommées, budget de crédits IA, modèle par défaut                                                             | 100 % des comptes testés ; captures assainies                              | Participant retiré ou fonction concernée en démonstration                                              |
| G3    | Animation données et administration poste       | J-14         | Harness imposé : agent notebook Fabric en session Local, restrictions d'outils des agents                                                                        | Fonctionnent sur un poste participant                                      | Édition de `notebook-content.py` et exécution portail ; objectifs agent marqués non validés            |
| G4    | Animation et administration Azure DevOps        | J-14         | Facturation, jobs parallèles, identités et contrôles posés par script, pour la démonstration du pipeline fédéré                                                  | Exécution de démonstration réussie                                         | Démonstration enregistrée                                                                              |
| G5    | Commanditaire et administration Copilot         | J-14         | Résidence des données, rétention, exclusion de contenu, journal d'audit                                                                                          | Accord écrit du commanditaire                                              | Pas d'atelier avec Copilot                                                                             |
| G6    | Administration Fabric                           | J-14         | Capacité F64 ou essai, Private Link du locataire, bursting désactivé, paramètre locataire des principaux de service                                              | 16 sessions Python simultanées et 1 session Spark de repli sans erreur 430 | Capacité supérieure, une session par binôme ou binômes réduits                                         |
| G7    | Animation Azure ML                              | J-14         | Workspace, rôle AzureML Data Scientist, quota serverless de 9 fois les vCPU retenus, environnement sklearn avec mlflow, data asset partagé, exécution de secours | Job témoin Completed                                                       | Exécution préparée examinée ; objectif job marqué non validé                                           |
| G8    | Animation et administration poste               | J-7          | Réseau et postes : PyPI, Fabric, Azure, Copilot ; droits d'installation, extensions, extension `az ml`, Python, `fabric-cicd`                                    | Lab F1 réussi par une identité participante                                | Postes de secours ou environnement hébergé validé par la sécurité                                      |
| G9    | Commanditaire                                   | J-14         | Report de Fabric Apps, CRUD, SQL Database et TypeScript ; remplacement par le modèle sémantique TMDL                                                             | Accord écrit                                                               | Démonstration TypeScript en lecture seule de 10 min à 15:30 ; modèle TMDL en démonstration enregistrée |
| G10   | Responsable de la protection des renseignements | J-14         | Catalogue de motifs fictifs de la skill `deidentification-qualite`                                                                                               | Validation écrite                                                          | Fuites limitées aux noms préfixés « Fictif »                                                           |
| G11   | Animation                                       | J-7 puis J-1 | Répétition chronométrée complète avec au moins 3 binômes simultanés (MERGE, sessions Python, job serverless), puis mini-rejeu et expiration des jetons           | Chaque lab tient dans son créneau                                          | Extensions retirées, points de contrôle activés                                                        |

## Politiques Copilot à capturer (G2)

L'administrateur Copilot capture les valeurs assainies des politiques suivantes. Une politique d'entreprise prime sur celle de l'organisation.

* « Copilot Chat in the IDE ».
* « Copilot Agent Mode in IDE Chat ».
* « Editor preview features ».
* « MCP servers in Copilot ».
* Onglet « Models » : modèle par défaut et modèles autorisés.
* « Opt in to preview features ».

Le budget de crédits IA par participant et le modèle par défaut sont configurés avant J-14. Aucune séquence ne dépend d'un modèle non autorisé.

## Points propres à l'atelier 2

* G3 conditionne l'usage de l'agent sur notebook ; le plan B ne bloque pas les labs.
* G6 conditionne la concurrence des 8 binômes : les notebooks interactifs ne sont pas mis en file et échouent avec une erreur 430 au-delà de la capacité.
* G7 conditionne le job Azure ML de chaque binôme au bloc F4.
* G10 conditionne le catalogue de fuites simulées utilisé aux labs F2 et F3.
