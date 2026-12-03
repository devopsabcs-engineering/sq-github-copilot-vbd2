// Génère docs/fr/assets/supports/atelier-donnees-fr.pptx et docs/fr/cours/storyboard.md
// à partir de la même structure de données, pour que le deck et son équivalent HTML restent identiques.
import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import PptxGenJS from "pptxgenjs";

const scriptDir = path.dirname(fileURLToPath(import.meta.url));
const repoRoot = path.resolve(scriptDir, "..", "..");
const deckPath = path.join(repoRoot, "docs", "fr", "assets", "supports", "atelier-donnees-fr.pptx");
const storyboardPath = path.join(repoRoot, "docs", "fr", "cours", "storyboard.md");

const LANG = "fr-CA";
const FONT = "Segoe UI";
const MONO = "Consolas";
const GENERIC_NAME = "Atelier GitHub Copilot";
const EXPECTED_SLIDES = 24;

const C = {
  blue: "0F5FA6",
  blueDark: "0B3A63",
  text: "1A1A1A",
  textSec: "404040",
  card: "EEF4FA",
  border: "8AA9C7",
  codeBg: "F3F3F3",
  white: "FFFFFF",
};

// Une entrée par diapositive, dans l'ordre du storyboard de la recherche (24 diapositives).
const slides = [
  {
    slot: "08:30",
    title: "Résultats du jour",
    objective: "Annoncer ce que chaque binôme aura prouvé à 16:30.",
    points: [
      "Lakehouse et notebook publiés deux fois par code, identifiants inchangés",
      "Médaillon bronze, argent et or sans fuite, tests verts",
      "Ridge comparé à deux références, MLflow et job Azure ML",
      "Copilot propose ; des tests et une personne décident",
    ],
    notes: "Présenter la journée par les preuves attendues, pas par les outils. Faire vérifier la connexion Copilot et l'accès au workspace de chaque binôme pendant cette diapositive.",
    transition: "Voyons le cas sur lequel nous allons travailler.",
  },
  {
    slot: "08:30",
    title: "Cas urgence synthétique et cas d'usage santé",
    objective: "Situer le cas, son usage et ses limites dans une organisation de santé.",
    points: [
      "Visites quotidiennes à l'urgence, 4 sites fictifs S01 à S04, 728 jours",
      "Prévoir visites_total du jour d avec l'information de la fin du jour d-1",
      "Usage visé : planifier des effectifs, jamais décider pour un patient",
      "Données entièrement générées, graine fixe 20261203",
    ],
    notes: "Insister sur l'usage de planification. Aucun dossier patient, aucun texte libre réel, aucun code d'établissement réel.",
    transition: "Ces données traversent trois couches.",
  },
  {
    slot: "08:30",
    title: "Architecture médaillon et contrat de données",
    objective: "Comprendre les trois couches et les comptes attendus à chacune.",
    points: [
      "Bronze brut : lot 1 de 2 860 entrées, lot 2 de 132",
      "Quarantaine de 60 lignes, un motif principal par ligne",
      "Lot 2 fusionné par MERGE : 112 insertions, 20 mises à jour",
      "Or découpé dans le temps : 2 156, 364 et 364 exemples",
    ],
    flow: ["Bronze : 2 992 entrées", "Argent : 2 912 lignes", "Or : 2 884 exemples", "Fabric et Azure ML"],
    diagramDescription: "Le bronze de 2 992 entrées devient un argent nettoyé et dépersonnalisé de 2 912 lignes, puis un or de 2 884 exemples utilisé par Fabric et Azure ML.",
    notes: "Les comptes viennent du contrat versionné dans src/urgence_synth/contrat.py et sont observés localement avec pytest, pas encore dans Fabric.",
    transition: "Avant de toucher aux données, posons les règles de dépersonnalisation.",
  },
  {
    slot: "08:30",
    title: "Dépersonnalisation, anonymisation et IA responsable",
    objective: "Distinguer les gestes du lab d'une anonymisation réglementaire.",
    points: [
      "Note libre supprimée, code opérateur pseudonymisé par HMAC-SHA256",
      "Sel fourni à l'exécution, jamais versionné ni journalisé",
      "Pas une anonymisation au sens du cadre québécois",
      "Aucune donnée réelle dans Copilot ; limites du modèle annoncées",
    ],
    notes: "Aucun avis juridique. L'anonymisation exige notamment une analyse des risques de réidentification et la supervision d'une personne compétente. Renvoyer à la page Gouvernance.",
    transition: "Voyons maintenant comment Copilot travaille sur un notebook.",
  },
  {
    slot: "09:00",
    title: "Harness et agent sur notebook",
    objective: "Savoir avec quel harness l'agent modifie un notebook Fabric.",
    points: [
      "Session Local de Copilot dans VS Code, vérifiée en G3",
      "Agent par défaut sur notebook-content.py",
      "Plan B : édition du fichier et exécution dans le portail",
      "Vérifier par les tests, pas par l'aisance de l'agent",
    ],
    notes: "Le harness Local est déprécié, avec un retrait annoncé en février 2027. Si G3 échoue, l'objectif agent sur notebook est marqué non validé.",
    transition: "Les consignes du dépôt guident chaque demande.",
  },
  {
    slot: "09:00",
    title: "Instructions et fichiers d'invite",
    objective: "Lancer une invite de lab identique pour tous les binômes.",
    points: [
      "Instructions du dépôt : langue, données fictives, interdits",
      "Une invite versionnée par lab de données : F2, F3 et F4",
    ],
    code: ".github/copilot-instructions.md\n.github/prompts/f2-profilage.prompt.md\n.github/prompts/f3-argent-merge.prompt.md\n.github/prompts/f4-entrainement.prompt.md",
    notes: "Ouvrir une invite et montrer ses exigences. Les instructions guident l'assistant ; elles ne remplacent pas un contrôle d'accès.",
    transition: "Les invites s'appuient sur une skill métier.",
  },
  {
    slot: "09:00",
    title: "Skill deidentification-qualite",
    objective: "Savoir ce que la skill apporte et quand elle est chargée.",
    points: [
      "Catalogue de motifs fictifs : Fictif, TEST-######, @example.org",
      "Ordre de priorité de la quarantaine et règles du sel",
      "Tests attendus pour l'argent, l'or et le rejeu",
    ],
    code: ".github/skills/deidentification-qualite/SKILL.md",
    notes: "Le catalogue de motifs est validé par la personne responsable de la protection des renseignements (G10).",
    transition: "Un second agent relit le code sans rien modifier.",
  },
  {
    slot: "09:00",
    title: "Agent de revue revue-donnees-sante",
    objective: "Distinguer l'agent qui écrit de l'agent qui relit.",
    points: [
      "Lecture seule : aucun fichier modifié, aucune cellule exécutée",
      "Écarts décrits par fichier, ligne et colonne, jamais par valeur",
      "Une consigne n'est pas une frontière : l'absence d'outils l'est",
    ],
    code: ".github/agents/revue-donnees-sante.agent.md",
    notes: "La restriction d'outils est déclarative ; elle reste à vérifier sur la version figée de VS Code (G3).",
    transition: "Un serveur MCP peut aussi fournir du contexte officiel.",
  },
  {
    slot: "09:00",
    title: "MCP Fabric en documentation",
    objective: "Montrer un serveur MCP sans identité ni accès à un workspace.",
    points: [
      "Paquet épinglé @microsoft/fabric-mcp@1.9.0, espace docs seulement",
      "Aucun outil de création, de suppression ni d'exécution",
      "Première démonstration retirée en cas de retard",
    ],
    code: ".mcp.json",
    notes: "Cinq minutes au plus. Vérifications G3 et G8 préalables ; repli sur la documentation officielle dans le navigateur.",
    transition: "Reste à choisir le moteur d'exécution du notebook.",
  },
  {
    slot: "09:00",
    title: "Notebook Python ou Spark",
    objective: "Justifier le notebook Python sans Spark pour le tronc commun.",
    points: [
      "Notebook Python à 2 vCores pour tous les binômes",
      "Spark réservé au repli du MERGE : notebook ArgentMergeSpark",
      "Au-delà de la capacité, les sessions interactives échouent en 430",
      "Aucun item Environment ; %pip seulement en extension",
    ],
    notes: "La concurrence de 16 sessions Python et d'une session Spark est vérifiée en G6. La démonstration de 20 minutes du bloc se termine ici.",
    transition: "À vous de publier le Lakehouse et le notebook par code.",
  },
  {
    slot: "09:45",
    title: "Lab F1 : fabric-cicd et deux publications",
    objective: "Publier les définitions deux fois et prouver des identifiants inchangés.",
    points: [
      "Un Lakehouse et un notebook Python, identité Azure CLI",
      "Seconde publication : aucun doublon, mêmes identifiants",
      "Publier ne charge ni table ni fichier",
    ],
    code: "az login\npython deploy/deploy.py --repository-directory lab/depart/fabric --workspace-id <workspace-du-binôme>",
    notes: "Durée 55 minutes. Version de fabric-cicd figée à J-14. Jamais unpublish_all_orphan_items. Point de contrôle : lab/solution/f1 et le dossier fabric.",
    transition: "Le même script tourne aussi dans un pipeline.",
  },
  {
    slot: "09:45",
    title: "Démonstration : pipeline fédéré",
    objective: "Montrer le même script exécuté sans secret dans Azure DevOps.",
    points: [
      "Pipeline pipelines/fabric-deploy.yml, déclenchement manuel",
      "Tâche AzureCLI@2 et fédération d'identité",
      "Paramètre locataire des principaux de service activé (G6)",
    ],
    flow: ["Pipeline Azure DevOps", "AzureCLI@2", "Fédération d'identité", "fabric-cicd", "Workspace de démonstration"],
    diagramDescription: "Le pipeline Azure DevOps lance la tâche AzureCLI@2, qui s'authentifie par fédération d'identité, puis exécute fabric-cicd vers le workspace de démonstration.",
    notes: "Démonstration de 5 minutes, avant le lab F1. Plan B : démonstration enregistrée (G4).",
    transition: "Après la pause, chargeons le bronze.",
  },
  {
    slot: "11:00",
    title: "Lab F2 : bronze et profilage",
    objective: "Charger le bronze sans le transformer et le profiler par agrégats.",
    points: [
      "CSV du point de contrôle f1 téléversés dans Files/urgence",
      "Empreintes SHA-256 comparées à data/provenance.md",
      "Invite /f2-profilage : comptes et agrégats seulement",
    ],
    notes: "Durée 60 minutes. Le téléversement par l'interface ou l'explorateur OneLake est à valider en répétition (G11).",
    transition: "Le profilage révèle des fuites et des défauts.",
  },
  {
    slot: "11:00",
    title: "Fuites détectées et tests rouges",
    objective: "Lire des tests rouges comme la preuve du travail restant.",
    points: [
      "30 lignes avec fuite : 10 Fictif, 10 TEST-######, 10 @example.org",
      "60 défauts : dates, sites, visites négatives, admissions, copies",
      "Cellule de test F2 en échec : note_saisie encore présente",
      "Jamais de ligne ni de note affichée, même générée",
    ],
    notes: "Le test local test_depart_echoue_sur_le_bronze prouve que les cellules de test du départ échouent sur le bronze.",
    transition: "Après le dîner, corrigeons ces écarts.",
  },
  {
    slot: "13:00",
    title: "Lab F3 : argent et quarantaine",
    objective: "Écrire les assertions avant les transformations et les rendre vertes.",
    points: [
      "Quarantaine de 60 lignes, motif principal selon la priorité",
      "note_saisie supprimée, saisi_par pseudonymisé avec le sel du jour",
      "Argent du lot 1 : 2 800 lignes, tests verts",
      "Relecture par l'agent revue-donnees-sante",
    ],
    notes: "Durée 70 minutes après 5 minutes de démonstration. Le sel est communiqué oralement et saisi sans affichage.",
    transition: "Le lot 2 arrive avec des corrections.",
  },
  {
    slot: "13:00",
    title: "MERGE du lot 2 et rejeu sans effet",
    objective: "Fusionner un lot incrémental et prouver l'idempotence.",
    points: [
      "Grain jour et site, mise à jour si row_version est plus récente",
      "112 insertions et 20 mises à jour, argent final de 2 912 lignes",
      "Rejeu du même lot : 0 insertion, 0 mise à jour",
      "Repli Spark SQL : notebook ArgentMergeSpark",
    ],
    notes: "La prise en charge du MERGE par deltalake dans un notebook Python reste à confirmer (G11). Ne jamais réécrire la table complète.",
    transition: "L'argent final alimente l'or.",
  },
  {
    slot: "13:00",
    title: "Or et découpage temporel",
    objective: "Construire des exemples sans fuite de cible.",
    points: [
      "lag1, lag7, moyenne d-7 à d-1 après décalage, jour de semaine, site",
      "2 884 exemples : 7 premiers jours exclus faute de lag7",
      "Jours 8-546, 547-637, 638-728 : 2 156, 364 et 364",
      "Corrections du lot 2 dans le test, en row_version 2",
    ],
    notes: "Jamais de découpage aléatoire. Les tests test_variables vérifient l'absence de fuite de cible.",
    transition: "Après la pause, entraînons un modèle.",
  },
  {
    slot: "14:30",
    title: "Lab F4 : références et MAE",
    objective: "Comparer un modèle classique à deux références simples.",
    points: [
      "Références : la veille et le même jour de la semaine précédente",
      "Ridge avec prétraitement ajusté sur l'apprentissage seulement",
      "MAE en visites, globale et par site ; test évalué une seule fois",
      "Aucune amélioration garantie : un échec reste un résultat",
    ],
    notes: "Durée 55 minutes : 20 dans Fabric, 30 dans Azure ML, 5 de comparaison. MAE de validation observées localement : 12,2 ; 7,2 ; 5,95.",
    transition: "Chaque exécution doit laisser une trace.",
  },
  {
    slot: "14:30",
    title: "MLflow dans Fabric",
    objective: "Journaliser explicitement une expérience reproductible.",
    points: [
      "Journalisation automatique désactivée",
      "Code, empreinte de l'entrée, découpage, paramètres et métriques",
      "Aucune donnée journalisée comme artefact",
    ],
    code: "mlflow.autolog(disable=True)\nwith mlflow.start_run():\n    mlflow.log_params(...)\n    mlflow.log_metric(...)",
    notes: "Invite /f4-entrainement. La présence de scikit-learn et de MLflow dans le notebook Python reste à vérifier (G11).",
    transition: "Le même script part maintenant dans Azure ML.",
  },
  {
    slot: "14:30",
    title: "Job Azure ML et MLOps",
    objective: "Soumettre le même entraînement et situer la suite MLOps.",
    points: [
      "Command job CLI v2, serverless, identité de l'utilisateur",
      "Entrée gold_urgence:1, environnement à version figée (G7)",
      "Soumis au plus tard à 14:55 ; bascule si non Running après 10 minutes",
      "Suite MLOps hors périmètre : registre, déploiement, surveillance",
    ],
    code: "az ml job create --file azureml/job.yml --resource-group <groupe> --workspace-name <espace>",
    notes: "Exécution préparée étiquetée « préexécutée » en cas de bascule ; l'objectif job est alors non validé. Aucun point de terminaison ni registre.",
    transition: "Voyons comment l'or se consomme.",
  },
  {
    slot: "15:30",
    title: "Modèle sémantique TMDL et requête SQL",
    objective: "Montrer la consommation de l'or en lecture seule.",
    points: [
      "Modèle TMDL en Direct Lake, publié par fabric-cicd",
      "Requête sur le point de terminaison SQL du Lakehouse",
    ],
    code: "SELECT site_code, COUNT_BIG(*) AS jours, SUM(target) AS visites\nFROM dbo.gold_urgence\nGROUP BY site_code\nORDER BY site_code;",
    notes: "Démonstration de 15 minutes : 10 pour le modèle, 5 pour la requête. Ni Fabric SQL Database ni application CRUD (G9).",
    transition: "Prouvons maintenant que tout se rejoue.",
  },
  {
    slot: "15:30",
    title: "Rejeu, preuves et limites",
    objective: "Rassembler des preuves vérifiables et nommer les limites.",
    points: [
      "Lab F5 : rejeu à 0 et 0, suite pytest verte",
      "Preuves consignées sans valeur de données",
      "Limites : données synthétiques, modèle simple, aucune anonymisation",
      "Un point de contrôle ne valide pas un objectif sauté",
    ],
    notes: "Lab de 10 minutes puis 5 minutes sur les limites. Ne rien promettre sur la performance en production.",
    transition: "Il reste à nettoyer.",
  },
  {
    slot: "16:00",
    title: "Nettoyage et coûts",
    objective: "Arrêter ce qui consomme et laisser le reste à l'organisateur.",
    points: [
      "Jobs Azure ML actifs annulés, jamais supprimés",
      "Sessions de notebook arrêtées, inventaire consigné",
      "Workspaces supprimés le lendemain par l'organisateur",
    ],
    notes: "Lab F6 de 15 minutes. Un Contributor ne peut pas supprimer le workspace ; ne jamais élever les droits pour terminer.",
    transition: "Terminons par votre propre cas.",
  },
  {
    slot: "16:00",
    title: "Fiche « mon cas », quiz et rétroaction",
    objective: "Ancrer l'apprentissage dans un cas réel et mesurer la progression.",
    points: [
      "Fiche « mon cas » : 10 minutes, sans donnée réelle",
      "Quiz post-atelier",
      "Rétroaction sur la journée",
    ],
    notes: "Rappeler qu'aucun objectif sauté n'est déclaré validé. Distribuer les liens d'évaluation.",
    transition: "Fin de la journée.",
  },
];

if (slides.length !== EXPECTED_SLIDES) {
  throw new Error(`Le deck doit compter ${EXPECTED_SLIDES} diapositives, pas ${slides.length}.`);
}
const titles = new Set(slides.map((slide) => slide.title));
if (titles.size !== slides.length) {
  throw new Error("Chaque diapositive doit avoir un titre unique.");
}

const number = (index) => String(index + 1).padStart(2, "0");

function buildDeck() {
  const pptx = new PptxGenJS();
  pptx.layout = "LAYOUT_WIDE";
  pptx.author = GENERIC_NAME;
  pptx.company = GENERIC_NAME;
  pptx.title = "Atelier GitHub Copilot : Fabric as code et ML classique";
  pptx.subject = "Fabric as code, dépersonnalisation et apprentissage automatique classique avec GitHub Copilot";
  pptx.theme = { headFontFace: FONT, bodyFontFace: FONT, lang: LANG };

  pptx.defineSlideMaster({
    title: "CONTENU",
    background: { color: C.white },
    objects: [
      { rect: { x: 0, y: 0, w: "100%", h: 0.15, fill: { color: C.blue } } },
      {
        text: {
          text: "Atelier GitHub Copilot : Fabric as code et ML classique",
          options: { x: 0.5, y: 7.0, w: 8, h: 0.3, fontFace: FONT, fontSize: 11, color: C.textSec, lang: LANG },
        },
      },
      {
        placeholder: {
          options: {
            name: "title", type: "title", x: 0.5, y: 0.35, w: 12.3, h: 0.9,
            fontFace: FONT, fontSize: 32, bold: true, color: C.blueDark, valign: "middle", lang: LANG,
          },
          text: "",
        },
      },
    ],
    slideNumber: { x: 12.2, y: 7.0, w: 0.8, h: 0.3, fontFace: FONT, fontSize: 11, color: C.textSec },
  });

  slides.forEach((slide) => {
    const s = pptx.addSlide({ masterName: "CONTENU" });
    s.addText(slide.title, { placeholder: "title" });

    s.addText(`${slide.slot} · ${slide.objective}`, {
      x: 0.5, y: 1.25, w: 12.3, h: 0.5,
      fontFace: FONT, fontSize: 18, italic: true, color: C.textSec, lang: LANG,
    });

    const hasSide = Boolean(slide.flow);
    const hasCode = Boolean(slide.code);
    const bodyWidth = hasSide ? 6.0 : 12.3;
    const bodyHeight = hasCode ? 2.6 : 4.8;

    s.addText(
      slide.points.map((point) => ({ text: point, options: { bullet: true } })),
      {
        x: 0.5, y: 1.95, w: bodyWidth, h: bodyHeight,
        fontFace: FONT, fontSize: 22, color: C.text, valign: "top", paraSpaceAfter: 10, lang: LANG,
      },
    );

    if (hasCode) {
      s.addText(slide.code, {
        x: 0.5, y: 4.7, w: 12.3, h: 2.0,
        fontFace: MONO, fontSize: 16, color: C.text, valign: "top",
        fill: { color: C.codeBg }, line: { color: C.border, width: 0.75 }, margin: 0.15,
      });
    }

    if (hasSide) {
      const boxHeight = 0.62;
      const gap = 0.28;
      slide.flow.forEach((label, step) => {
        const y = 1.95 + step * (boxHeight + gap);
        s.addText(label, {
          shape: pptx.shapes.ROUNDED_RECTANGLE,
          x: 7.4, y, w: 5.2, h: boxHeight, rectRadius: 0.1,
          fill: { color: C.card }, line: { color: C.border, width: 1 },
          fontFace: FONT, fontSize: 16, color: C.blueDark, align: "center", valign: "middle", lang: LANG,
        });
        if (step < slide.flow.length - 1) {
          s.addShape(pptx.shapes.LINE, {
            x: 10.0, y: y + boxHeight, w: 0, h: gap,
            line: { color: C.blue, width: 1.5, endArrowType: "triangle" },
          });
        }
      });
      s.addText(`Description du schéma : ${slide.diagramDescription}`, {
        x: 0.5, y: 6.25, w: 12.3, h: 0.6,
        fontFace: FONT, fontSize: 13, color: C.textSec, lang: LANG,
      });
    }

    s.addNotes(`${slide.notes}\n\nTransition : ${slide.transition}`);
  });

  return pptx;
}

function mermaidFlow(labels) {
  const lines = ["```mermaid", "flowchart LR"];
  labels.forEach((label, index) => {
    const node = `n${index}["${label}"]`;
    lines.push(index === 0 ? `    ${node}` : `    n${index - 1} --> ${node}`);
  });
  lines.push("```");
  return lines.join("\n");
}

function buildStoryboard() {
  const out = [
    "---",
    "title: Storyboard du deck données",
    "description: Équivalent HTML des 24 diapositives du deck de l'atelier données, avec objectifs, notes et transitions",
    "ms.date: 2026-12-03",
    "ms.topic: reference",
    "keywords:",
    "  - storyboard",
    "  - diapositives",
    "  - animation",
    "estimated_reading_time: 12",
    "---",
    "",
    "<!-- Fichier généré par scripts/deck/build-deck.mjs : modifier la structure de données du script, puis régénérer. -->",
    "",
    "## Utilisation",
    "",
    "Ce storyboard est l'équivalent accessible du deck [atelier-donnees-fr.pptx](../assets/supports/atelier-donnees-fr.pptx). Il compte 24 diapositives réparties dans les créneaux de théorie, de démonstration et d'introduction des labs ; les diapositives n'ajoutent aucun temps à l'[agenda](../agenda.md). Les commandes complètes figurent dans les [guides de labs](../labs/index.md).",
    "",
    "| Créneau | Diapositives |",
    "|---------|--------------|",
  ];

  const bySlot = new Map();
  slides.forEach((slide, index) => {
    if (!bySlot.has(slide.slot)) bySlot.set(slide.slot, []);
    bySlot.get(slide.slot).push(number(index));
  });
  for (const [slot, numbers] of bySlot) {
    const range = numbers.length === 1 ? numbers[0] : `${numbers[0]}-${numbers[numbers.length - 1]}`;
    out.push(`| ${slot.padEnd(7)} | ${range.padEnd(12)} |`);
  }
  out.push("");

  let currentSlot = "";
  slides.forEach((slide, index) => {
    if (slide.slot !== currentSlot) {
      currentSlot = slide.slot;
      out.push(`## Créneau ${slide.slot}`, "");
    }
    out.push(`### Diapositive ${number(index)} : ${slide.title}`, "");
    out.push(`* Objectif : ${slide.objective}`);
    out.push("* Contenu :");
    slide.points.forEach((point) => out.push(`    * ${point}`));
    out.push("");
    if (slide.code) {
      out.push("```text", slide.code, "```", "");
    }
    if (slide.flow) {
      out.push(mermaidFlow(slide.flow), "");
      out.push(`Description du schéma : ${slide.diagramDescription}`, "");
    }
    out.push(`Notes : ${slide.notes}`, "");
    out.push(`Transition : ${slide.transition}`, "");
  });

  return `${out.join("\n").trimEnd()}\n`;
}

const pptx = buildDeck();
await mkdir(path.dirname(deckPath), { recursive: true });
await pptx.writeFile({ fileName: deckPath });

await mkdir(path.dirname(storyboardPath), { recursive: true });
await writeFile(storyboardPath, buildStoryboard(), "utf8");

console.log(`Deck : ${path.relative(repoRoot, deckPath)} (${slides.length} diapositives)`);
console.log(`Storyboard : ${path.relative(repoRoot, storyboardPath)}`);
