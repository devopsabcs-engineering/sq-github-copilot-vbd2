---
name: deidentification-qualite
description: "Catalogue de motifs fictifs, règles de quarantaine, pseudonymisation et tests attendus pour le médaillon de l'atelier 2 (urgence quotidienne par site fictif). Use when: dépersonnalisation, fuite, note_saisie, saisi_par, pseudonymisation, quarantaine, bronze, argent, or, MERGE, row_version, tests de qualité, motif interdit."
---

<!-- à vérifier (G3) : chargement automatique de la skill par l'agent par défaut en session Local et par l'agent revue-donnees-sante dans la version figée de VS Code. -->

# Dépersonnalisation et qualité

Règles déterministes pour passer du bronze brut à l'argent nettoyé et dépersonnalisé, puis à l'or prêt pour l'apprentissage, sur des données entièrement générées. Copilot propose le code et les tests ; une personne décide de l'exécution.

## Quand l'utiliser

* Écrire ou revoir les cellules de profilage, de quarantaine, de dépersonnalisation, de fusion du lot 2 ou de construction de l'or.
* Écrire ou revoir les assertions du notebook et les tests `pytest` du paquet `urgence_synth`.
* Vérifier qu'aucun motif sensible ne subsiste en argent ou en or.

## Message réglementaire obligatoire

Reprendre ce message dans toute synthèse ou démonstration :

> Ces gestes ne constituent pas une anonymisation au sens du Règlement sur l'anonymisation des renseignements personnels (RLRQ, chapitre A-2.1, r. 0.1), qui exige notamment une analyse des risques de réidentification et la supervision d'une personne compétente. Le lab applique une dépersonnalisation pédagogique sur des données fictives.

## Catalogue de motifs

| Code | Motif recherché | Expression indicative | Traitement |
| --- | --- | --- | --- |
| `fake_test_id` | Identifiant fictif | `TEST-\d{6}` | Détecté dans `note_saisie`, note supprimée |
| `example_email` | Courriel du domaine réservé | `[\w.+-]+@example\.org` | Détecté dans `note_saisie`, note supprimée |
| `fictif_name` | Nom préfixé « Fictif » | `\bFictif\s+\w+` | Détecté dans `note_saisie`, note supprimée |
| `any_email` | Tout courriel | `[\w.+-]+@[\w-]+(\.[\w-]+)+` | Aucun hors `example.org` en bronze ; aucun en argent et en or |
| `forbidden_id_shape` | 4 lettres suivies de 8 chiffres | `\b[A-Za-z]{4}\d{8}\b` | Aucune occurrence nulle part, y compris dans le générateur et les tests |

* Ne jamais écrire d'exemple concret du motif interdit ; tester son absence avec l'expression seulement.
* La détection sert au profilage et aux tests ; la protection repose sur la suppression de la colonne, pas sur la détection.

## Règles de quarantaine

Chaque ligne rejetée reçoit un seul motif principal, le premier qui s'applique dans cet ordre :

| Priorité | `quarantine_reason` | Condition |
| --- | --- | --- |
| 1 | `invalid_date` | `visit_date` ne se convertit pas en date valide ou sort de la plage du contrat |
| 2 | `unknown_site` | `site_code` hors de `S01`, `S02`, `S03`, `S04` |
| 3 | `negative_visits` | `visites_total < 0` |
| 4 | `admissions_gt_visits` | `admissions > visites_total` |
| 5 | `exact_duplicate` | Copie stricte d'une ligne déjà retenue ; la première occurrence reste en argent |

* La quarantaine conserve `source_row`, `batch_id`, `row_version` et `quarantine_reason`, sans `note_saisie`.
* Une ligne propre qui contient une fuite n'est pas mise en quarantaine : elle reste en argent, note supprimée.

## Dépersonnalisation en argent

* Supprimer la colonne `note_saisie` ; ne pas la masquer ni la tronquer.
* Remplacer `saisi_par` par une empreinte HMAC-SHA256 hexadécimale calculée avec un sel fourni en paramètre d'exécution (variable d'environnement ou paramètre de notebook), jamais versionné ni journalisé.
* Refuser l'exécution si le sel est absent ou vide ; ne jamais prévoir de sel par défaut.
* Ne pas appeler Presidio dans le tronc commun ; il reste une extension communautaire sans garantie de détection.

## Fusion du lot 2

* Clé de fusion : (`visit_date`, `site_code`).
* Mettre à jour seulement si `row_version` entrant est supérieur à la version en argent ; insérer les clés absentes.
* Rejouer le lot 2 doit produire 0 insertion et 0 mise à jour.

## Or et découpage

* Cible : `visites_total` du jour d, avec l'information disponible à la fin du jour d-1.
* Variables : `lag1`, `lag7`, moyenne des jours d-7 à d-1 calculée après décalage, jour de la semaine, site.
* Découpage temporel uniquement ; aucun découpage aléatoire.

## Tests attendus

Les comptes exacts figurent dans [contrat-donnees.md](./references/contrat-donnees.md). Chaque test vérifie au minimum :

* Comptes du bronze, de l'argent, de la quarantaine, de l'or et du découpage.
* Un seul motif principal par ligne en quarantaine et la répartition par motif.
* 30 fuites détectées en bronze et 0 motif résiduel en argent et en or ; absence de `note_saisie` en argent et en or.
* Absence du motif interdit dans toutes les couches et dans le code généré.
* Rejeu du lot 2 sans effet.
* Absence de fuite de cible : modifier une valeur future ne change aucune variable passée.
* Cibles des jours corrigés lues en `row_version` 2.
* Échec explicite si le sel de pseudonymisation est absent.

## Procédure

1. Profiler le bronze et compter les motifs du catalogue ; écrire les assertions qui échouent sur le bronze.
2. Écrire les règles de quarantaine dans l'ordre de priorité, puis la suppression de la note et la pseudonymisation.
3. Écrire la fusion du lot 2 et le test de rejeu.
4. Écrire l'or et le découpage, puis le test de fuite de cible.
5. Terminer par les hypothèses, les tests non exécutés et le message réglementaire.

La démonstration du serveur MCP Fabric, limitée à la documentation, est décrite dans [mcp-fabric-docs.md](./references/mcp-fabric-docs.md).
