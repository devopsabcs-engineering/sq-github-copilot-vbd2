# Contrat de données de l'atelier 2

Contrat proposé pour le générateur à graine fixe. Les comptes deviennent des résultats observés seulement après exécution des tests du paquet `urgence_synth`, consignés dans `data/provenance.md`. Toutes les valeurs sont générées ; aucun enregistrement réel n'est utilisé.

## Grain et colonnes

* Grain : un jour et un site fictif.
* Période : 728 jours, du lundi 2024-01-01 au dimanche 2025-12-28 (jour 1 à jour 728).
* Sites : `S01`, `S02`, `S03`, `S04`.

| Colonne | Contrainte |
| --- | --- |
| `source_row` | Numéro de ligne dans le fichier source |
| `batch_id` | Lot 1 ou lot 2 |
| `row_version` | 1 pour le lot 1 ; 2 pour les corrections du lot 2 |
| `visit_date` | Date valide de la période |
| `site_code` | `S01` à `S04` |
| `visites_total` | Entier >= 0 |
| `admissions` | Entier >= 0 et <= `visites_total` |
| `civieres_occupees_8h` | Entier >= 0 |
| `note_saisie` | Texte libre ; supprimé en argent |
| `saisi_par` | Code opérateur fictif ; pseudonymisé en argent |

## Lots

| Élément | Comptes |
| --- | --- |
| Lot 1, jours 1 à 700 | 2 800 lignes propres (700 x 4) |
| Défauts du lot 1 | 60 : 10 dates invalides, 10 visites négatives, 10 admissions supérieures aux visites, 10 sites inconnus, 20 copies strictes |
| Lot 1 total | 2 860 entrées |
| Fuites simulées | 30 lignes propres du lot 1 : 10 noms préfixés « Fictif », 10 identifiants `TEST-######`, 10 courriels `@example.org` dans `note_saisie` |
| Lot 2, jours 701 à 728 | 112 nouvelles lignes (28 x 4) |
| Corrections du lot 2 | 20 lignes des jours 696 à 700 (5 x 4), `row_version` 2 |
| Lot 2 total | 132 entrées |
| Bronze total | 2 860 + 132 = 2 992 entrées |

## Couches

| Couche | Attendu |
| --- | --- |
| Quarantaine | 60 lignes, un seul motif principal chacune : 10 `invalid_date`, 10 `unknown_site`, 10 `negative_visits`, 10 `admissions_gt_visits`, 20 `exact_duplicate` |
| Argent après lot 1 | 2 800 lignes, sans `note_saisie`, `saisi_par` pseudonymisé |
| Argent après lot 2 | 2 912 lignes (728 x 4), dont 112 insertions et 20 mises à jour |
| Rejeu du lot 2 | 0 insertion, 0 mise à jour |
| Or | (728 - 7) x 4 = 2 884 exemples, cibles des jours 8 à 728 |

## Découpage temporel

| Ensemble | Jours cibles | Exemples |
| --- | --- | --- |
| Apprentissage | 8 à 546 | 2 156 |
| Validation | 547 à 637 | 364 |
| Test | 638 à 728 | 364 |
| Total | 8 à 728 | 2 884 |

Les corrections des jours 696 à 700 tombent dans le test : un test prouve que leur cible utilise `row_version` 2.

## Garde-fous

* Graine fixe consignée dans `data/provenance.md` avec l'empreinte SHA-256 des fichiers générés.
* Aucun identifiant de 4 lettres suivies de 8 chiffres, dans aucune couche ni dans le code.
* Aucun courriel hors `example.org` en bronze ; aucun courriel, nom « Fictif » ni identifiant `TEST-` en argent et en or.
* Aucune colonne `note_saisie` en argent ni en or.
