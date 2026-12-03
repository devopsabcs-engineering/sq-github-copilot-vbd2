---
title: Gouvernance
description: Gouvernance Copilot, résidence des données, dépersonnalisation et anonymisation, et IA responsable pour l'atelier 2.
ms.date: 2026-12-03
ms.topic: concept
---

## Données de l'atelier

Toutes les données de l'atelier sont générées par un programme à graine fixe. Elles ne proviennent d'aucun export de production et ne contiennent aucun renseignement personnel.

* Identifiants fictifs au format `TEST-######` uniquement.
* Courriels fictifs dans le domaine `example.org` uniquement.
* Noms fictifs toujours préfixés « Fictif ».
* Aucun motif de 4 lettres suivies de 8 chiffres, pour éviter toute ressemblance avec un numéro réel.
* Sites fictifs S01 à S04, sans code d'établissement réel.

Ne jamais coller dans Copilot, dans un notebook ou dans une demande de tirage une donnée réelle, un extrait de système ou un nom d'environnement.

## Dépersonnalisation et anonymisation

Les deux notions sont distinctes. Cette section présente des concepts ; elle ne constitue pas un avis juridique.

* **Dépersonnalisation** : réduire le caractère identifiant de données, par exemple en supprimant un champ libre ou en remplaçant un identifiant par un pseudonyme. La personne peut rester identifiable par recoupement ou par la clé de pseudonymisation.
* **Pseudonymisation** : forme de dépersonnalisation où un identifiant est remplacé par une valeur dérivée, ici un hachage salé dont le sel n'est jamais versionné.
* **Anonymisation** : rendre irréversible, en tout temps, l'identification directe ou indirecte d'une personne. Au Québec, le [Règlement sur l'anonymisation des renseignements personnels (RLRQ, chapitre A-2.1, r. 0.1)](https://www.legisquebec.gouv.qc.ca/fr/document/rc/A-2.1,%20r.%200.1) encadre cette opération. Il prévoit notamment une analyse des risques de réidentification et la supervision d'une personne compétente.
* Les renseignements de santé et de services sociaux relèvent en outre de la [Loi sur les renseignements de santé et de services sociaux (RLRQ, chapitre R-22.1)](https://www.legisquebec.gouv.qc.ca/fr/document/lc/R-22.1).

!!! danger "Ce lab n'est pas une anonymisation réglementaire"
    Les gestes pratiqués aux labs F2 et F3 (suppression de la note libre, pseudonymisation du code opérateur, quarantaine) sont de la dépersonnalisation appliquée à des données synthétiques. Ils ne constituent pas une anonymisation au sens du règlement québécois et ne doivent pas être présentés comme tels. Tout projet réel exige l'avis de la personne responsable de la protection des renseignements personnels de l'organisation.

Le catalogue de motifs fictifs utilisé par la skill `deidentification-qualite` est validé par écrit par cette personne avant J-14 (point G10).

## Gouvernance Copilot

* Licences Copilot Business ou Enterprise attribuées à chaque participant.
* Politiques de l'organisation capturées et validées avant J-14 (point G2) : Copilot Chat dans l'IDE, mode agent, fonctions en préversion, serveurs MCP, modèles autorisés.
* Budget de crédits IA par participant et modèle par défaut imposé.
* Consigne de dépôt dans `.github/copilot-instructions.md` : réponses en français du Québec, identifiants de code en anglais, interdiction de coller des données réelles.
* Agents en lecture seule pour la revue ; aucun outil destructif du serveur MCP Fabric.

Une instruction n'est pas un contrôle d'accès. Les permissions effectives viennent des politiques, des rôles et des approbations, pas du texte des consignes.

## Résidence des données

La résidence des données de GitHub Copilot est offerte aux États-Unis et dans l'Union européenne, sans région canadienne. Les invites et le code soumis à Copilot transitent donc hors du Canada.

Message de sensibilisation présenté en ouverture, à valider par écrit par le commanditaire (point G5) :

> Pendant cet atelier, les invites et le code transitent hors du Canada. Les données utilisées sont entièrement synthétiques et ne contiennent aucun renseignement personnel. La Loi 25 encadre la communication de renseignements personnels hors du Québec ; ce rappel est une sensibilisation et non un avis juridique.

Les ressources Azure et Fabric de formation sont situées au Canada, dans une région confirmée par l'administration à J-14.

## Rétention, exclusion de contenu et audit

Les points suivants sont **à confirmer avant J-14 (G5)** à partir des pages officielles à jour :

* rétention des invites et des suggestions pour Copilot Business ou Enterprise ;
* non-utilisation des données de l'organisation pour l'entraînement des modèles ;
* comportement de l'exclusion de contenu en mode agent ;
* accès au journal d'audit Copilot.

## IA responsable

* Copilot propose ; une personne relit, corrige et décide. Les corrections humaines sont tracées dans la demande de tirage.
* Les tests déterministes de dépersonnalisation priment sur l'avis d'un agent.
* La prévision du nombre de visites sert l'apprentissage. Elle ne formule aucune recommandation clinique ni décision d'organisation des soins.
* Un modèle moins bon que les modèles de référence reste un résultat pédagogique valable ; aucune performance n'est promise.
* Un objectif sauté ou remplacé par une exécution préparée est déclaré non validé.
