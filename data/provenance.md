# Provenance des données générées

Toutes les valeurs sont générées ; aucun enregistrement réel n'est utilisé. Fichier produit par `python scripts/construire_notebooks.py --points-de-controle` ; ne pas modifier à la main.

## Générateur

* Graine : `20261203`.
* Algorithme : `numpy.random.default_rng` (PCG64), paquet `urgence_synth.generation`.
* Version du générateur : `1.0.0`.
* Sel de pseudonymisation des points de contrôle argent : fourni à l'exécution, jamais consigné.

## Empreintes SHA-256

| Fichier | SHA-256 |
| --- | --- |
| `data/generated/bronze_lot1.csv` | `f7f7a7fb7361c20ae8543209f0cdce9ab8d2cf20f1cfbbd0686f2326ac8bd3a9` |
| `data/generated/bronze_lot2.csv` | `a8771d8eae0bce6783af7a98bb2a86b5e963c461128ab03a79be0ed6f31e7319` |
| `lab/solution/f1/bronze_lot1.csv` | `f7f7a7fb7361c20ae8543209f0cdce9ab8d2cf20f1cfbbd0686f2326ac8bd3a9` |
| `lab/solution/f1/bronze_lot2.csv` | `a8771d8eae0bce6783af7a98bb2a86b5e963c461128ab03a79be0ed6f31e7319` |
| `lab/solution/f2/silver_lot1.csv` | `b559e79050de219f4447e0657434cf8c4208b872c47e6b68df799f767fe52e21` |
| `lab/solution/f2/quarantine_lot1.csv` | `5539e2f8592ca1adb61571b9cab95b7797231acc78f7c2276aef96a9c16db18c` |
| `lab/solution/f3/silver_urgence.csv` | `d5a1731a3c766441312f11d0ee4ec52d422cec83863750e98b28c30964d71d8d` |
| `lab/solution/f3/quarantine_urgence.csv` | `5539e2f8592ca1adb61571b9cab95b7797231acc78f7c2276aef96a9c16db18c` |
| `lab/solution/f4/gold_urgence.csv` | `dd43937645c5c10756df87b9eff3d191aea532ec1c85c611756bb0db01d6c0ff` |
| `lab/solution/f5/metriques.csv` | `754a75b275262c3f650fb431f79f39ecebc88a84bd8e6c413f73456c561e0e6d` |

Les fichiers de `data/generated/` ne sont pas versionnés ; leur empreinte égale celle de `lab/solution/f1/`.

## Comptes observés localement

| Élément | Compte |
| --- | --- |
| Bronze lot 1 | 2860 |
| Bronze lot 2 | 132 |
| Bronze total | 2992 |
| Lignes avec fuite en bronze | 30 |
| Argent après lot 1 | 2800 |
| Quarantaine | 60 |
| Insertions du lot 2 | 112 |
| Mises à jour du lot 2 | 20 |
| Rejeu du lot 2 (insertions, mises à jour) | 0, 0 |
| Argent final | 2912 |
| Or | 2884 |
| Apprentissage, validation, test | 2156, 364, 364 |

Comptes observés localement avec pytest, pas encore dans Fabric (À valider en répétition (G11)).

## MAE observées localement

| Méthode | Ensemble | MAE |
| --- | --- | --- |
| baseline_lag1 | validation | 12.2005 |
| baseline_lag7 | validation | 7.2060 |
| ridge | validation | 5.9513 |
| baseline_lag1 | test | 13.6016 |
| baseline_lag7 | test | 8.9396 |
| ridge | test | 7.3744 |
