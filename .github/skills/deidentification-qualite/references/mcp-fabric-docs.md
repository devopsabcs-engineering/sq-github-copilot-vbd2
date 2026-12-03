# Serveur MCP Fabric : documentation seulement

<!-- à vérifier (G3/G8) : lecture de .mcp.json (racine mcpServers) par la version figée de VS Code, existence du paquet npm @microsoft/fabric-mcp à la version épinglée, Node.js 22 ou plus sur les postes, sortie réseau vers le registre npm, et limitation effective des outils exposés à l'espace docs. -->

Démonstration animateur de 5 minutes au plus. Elle montre qu'un serveur MCP peut fournir un contexte officiel sans accès à un environnement Fabric. Elle est omise si une des vérifications ci-dessus échoue ; l'objectif correspondant est alors marqué non validé.

## Configuration retenue

Le fichier `.mcp.json` à la racine du dépôt déclare un seul serveur, `fabric-docs`, démarré avec `--namespace docs`. Le filtrage par espace restreint la découverte et l'appel des outils ; les outils de documentation lisent des ressources groupées dans le paquet, sans connexion à Fabric ni identité configurée.

| Élément | Valeur | Statut |
| --- | --- | --- |
| Paquet | `@microsoft/fabric-mcp@1.9.0` | Version épinglée, à vérifier (G3/G8) |
| Espace exposé | `docs` | Documenté dans le README du serveur |
| Outils attendus | `docs_list-item-types`, `docs_item-api-spec`, `docs_platform-api-spec`, `docs_item-definitions`, `docs_best-practices`, `docs_api-examples` | À confirmer dans la liste d'outils de VS Code |
| Identité | Aucune | Aucune variable d'authentification dans la configuration |

## Interdits

* Ne jamais ajouter les espaces `core`, `jobs`, `onelake` ou `datafactory` : ils exposent des outils de création, de suppression d'espace de travail ou d'élément, et d'exécution de jobs.
* Ne jamais utiliser l'extension VS Code du serveur avec une liste `fabricMcp.enabledServices` vide, qui active tous les espaces.
* Ne jamais ajouter de secret, de fichier d'environnement ni d'identifiant de locataire dans `.mcp.json`.
* Ne jamais remplacer la version épinglée par `latest`.

## Déroulé de la démonstration

1. Afficher la liste des outils du serveur `fabric-docs` et constater l'absence d'outils `core_` et `jobs_`.
2. Demander : « Avec l'outil de définitions d'éléments, montre les parties attendues d'une définition de notebook Fabric. »
3. Comparer la réponse avec la définition versionnée dans `fabric/Preparation.Notebook/`.

## Repli

Si le serveur ne démarre pas ou si une politique interdit MCP, présenter la page officielle des définitions d'éléments Fabric dans le navigateur et marquer la démonstration MCP comme non validée.
