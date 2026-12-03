# Scripts organisateur de l'atelier 2

Scripts PowerShell 7 exécutés par l'organisateur, jamais par les participants. Chaque script accepte `-WhatIf` et `-Confirm`. Aucun identifiant d'environnement n'est versionné : les valeurs sont passées en paramètre ou lues dans un fichier local `*.local.csv`, ignoré par Git.

| Script                       | Rôle                                                                                                            | Statut                        |
|------------------------------|-----------------------------------------------------------------------------------------------------------------|-------------------------------|
| `Initialiser-Workspaces.ps1` | Crée un workspace Fabric par binôme, l'affecte à la capacité et ajoute les membres comme Contributor            | À valider (G6)                |
| `Enregistrer-DataAsset.ps1`  | Enregistre l'or partagé comme data asset Azure ML `uri_file` à version explicite, après contrôle de l'empreinte | À valider en répétition (G11) |
| `Nettoyer.ps1`               | Inventorie et supprime les seuls workspaces préfixés, annule les jobs Azure ML en cours                         | À valider (G6)                |

## Ordre d'exécution

1. Se connecter avec `az login` au compte organisateur.
2. Lancer chaque script avec `-WhatIf` et relire l'inventaire.
3. Relancer sans `-WhatIf` après validation.
4. Après l'atelier, lancer `Nettoyer.ps1 -WhatIf`, puis `Nettoyer.ps1 -Confirm`.

## Fichier des binômes

CSV local hors dépôt, une ligne par membre :

```text
Binome,ObjectId
b01,<identifiant d'objet Entra du membre>
b01,<identifiant d'objet Entra du second membre>
```

Les jetons d'accès restent en mémoire ; aucun script ne les affiche ni ne les écrit.
