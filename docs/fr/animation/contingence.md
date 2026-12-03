---
title: Contingence
description: Matrice de panne de l'atelier 2 et préparation des miroirs de paquets et des points de contrôle.
ms.date: 2026-12-03
ms.topic: troubleshooting
---

## Principe

Chaque panne a une réponse préparée avant la journée. Un point de contrôle permet de continuer ; il ne prouve pas la réussite de la manipulation sautée. L'objectif concerné est alors marqué non validé.

## Matrice de panne

| Panne                                       | Réponse                                                                                                        |
|---------------------------------------------|----------------------------------------------------------------------------------------------------------------|
| Copilot indisponible ou modèle bloqué       | Code généré de référence et démonstration enregistrée ; objectif « génération par Copilot » marqué non validé. |
| Harness Local interdit ou indisponible      | Édition de `notebook-content.py` et exécution depuis le portail ; objectif « agent sur notebook » non validé.  |
| PyPI bloqué                                 | Miroir approuvé ou paquets préinstallés dans le conteneur de développement.                                    |
| MCP Fabric bloqué                           | Démonstration retirée en premier, selon la règle de retard ; documentation officielle consultée directement.   |
| Fabric en erreur 430 ou indisponible        | Binômes regroupés ; points de contrôle bronze, argent et or ; résultats préenregistrés.                        |
| MERGE non pris en charge en notebook Python | Repli Spark SQL préparé, une session Spark par binôme regroupé.                                                |
| Azure ML en file ou quota épuisé            | Exécution préparée examinée, étiquetée « préexécutée » ; objectif job non validé.                              |
| Portail Azure indisponible                  | Vérification par Azure CLI et extension `ml`.                                                                  |
| Pipeline de démonstration indisponible      | Démonstration enregistrée du même script `fabric-cicd`.                                                        |

## Préparation des paquets Python

Le réseau client peut bloquer PyPI. Avant J-7 (G8), l'animation prépare un répertoire de roues aux versions figées :

```shell
python -m pip download -r requirements-lab.txt -d wheelhouse
```

Le jour J, en cas de blocage :

```shell
python -m pip install --no-index --find-links wheelhouse -r requirements-lab.txt
```

Le fichier `requirements-lab.txt` et le répertoire `wheelhouse` sont fournis par l'animation. Ils n'entrent jamais dans le dossier publié du site.

## Points de contrôle de données

* Bronze du lot 1 chargé.
* Argent après dépersonnalisation et quarantaine, tests verts.
* Argent après MERGE du lot 2.
* Or avec découpage temporel.
* Expérience MLflow terminée et exécution Azure ML préparée.

Chaque point de contrôle est généré par le même code que les labs, à partir de données synthétiques à graine fixe.
