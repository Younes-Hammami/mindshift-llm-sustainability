// Run with the bundled Codex Artifact Tool. Preserves the supplied 16-slide deck.
import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";
const root = process.cwd();
const modules = process.env.RUNTIME_NODE_MODULES;
const skill = process.env.PRESENTATIONS_SKILL_DIR;
if (!modules || !skill)
  throw Error("Set RUNTIME_NODE_MODULES and PRESENTATIONS_SKILL_DIR");
const { FileBlob, PresentationFile } = await import(
  pathToFileURL(path.join(modules, "@oai/artifact-tool/dist/artifact_tool.mjs"))
    .href
);
const source = path.resolve(process.argv[2]);
const dir = path.join(root, "artifacts/private");
const deck = await PresentationFile.importPptx(await FileBlob.load(source));
const records = (
  await deck.inspect({
    select: "$.slides[*]",
    include: ["id", "index", "elements.id", "elements.text"],
  })
).records;
const changes = {
  "Équipe : [Votre nom] & Younes Hammami":
    "Équipe : Yasmine Affes & Younes Hammami",
  "Plateforme B2B de choix, de contrôle et d’optimisation\nenvironnementale des modèles d’intelligence artificielle.":
    "Plateforme B2B pour les PME et les équipes\nqui utilisent des API de modèles de langage.",
  "Source : Agence internationale de l’énergie (AIE), Key Questions on Energy and AI (2026).":
    "Source : cahier officiel MindShift 3.0, sections 1 et 2.",
  "485 TWh — 2025": "Des usages quotidiens",
  "Consommation mondiale estimée d’électricité des centres de données.":
    "Les équipes utilisent les LLM pour écrire, programmer et raisonner.",
  "950 TWh — 2030": "Des ressources mobilisées",
  "Projection de la consommation mondiale : presque le double en cinq ans.":
    "Chaque réponse mobilise une infrastructure qui utilise de l’électricité et de l’eau.",
  "L’IA contribue fortement à la croissance de la demande des data centers.":
    "Le bon choix dépend de la tâche, de la qualité et de l’impact estimé.",
  "Sources : CSO Irlande, Data Centres Metered Electricity Consumption 2025 (07/07/2026) ; Google Environmental Report 2026.":
    "Source : dataset officiel, impacts par requête et paramètres d’infrastructure.",
  "23 %": "Énergie et carbone",
  "Part de l’électricité mesurée consommée par les data centers en Irlande en 2025 (contre 5 % en 2015).":
    "Le bilan carbone dépend de l’énergie et du réseau électrique associé à la configuration.",
  "Il faut comparer l’énergie, le CO₂ et l’eau — pas un indicateur isolé.":
    "Comparer les ressources ensemble révèle les compromis.",
  "GreenProof : prouver avant de changer de modèle": "AI Model Comparison",
  "WaterTrap + ReboundGuard : les faux gains":
    "Compromis environnementaux et effet rebond",
  WaterTrap: "Environmental Trade-offs",
  ReboundGuard: "Usage Impact Simulator",
  "59 402": "59 407",
  "profils traités (deck Younes)": "profils après déduplication",
  "Streamlit : Manager & Employé":
    "FastAPI, HTML/CSS/JS\nManager et Employé authentifiés",
  "GreenProof + contraintes + scoring écologique":
    "Benchmarks, contraintes\net priorité environnementale",
  "Fichier JSON partagé, versionné":
    "SQLite par entreprise\nSessions et politiques versionnées",
  "Pytest + évaluation sur prompts":
    "Pytest, navigateur réel\net évaluation reproductible",
  "Pas d’entraînement d’un nouveau LLM ; l’innovation réside dans les règles et les décisions fondées sur les données.":
    "Autorisations côté serveur. Mots de passe hachés. Aucun repli vers une configuration interdite.",
  "GreenProof + WaterTrap + ReboundGuard + Smart Router":
    "Comparaisons datées et routage sous contraintes",
  "GreenProof PASS / FAIL / INSUFFICIENT DATA":
    "AI Model Comparison\nPASS / FAIL / INSUFFICIENT DATA",
  "WaterTrap + ReboundGuard":
    "Environmental Trade-offs\nUsage Impact Simulator",
  "EcoReceipt avec hypothèses et baseline":
    "AI Usage Report\nHypothèses et référence fixe",
  "ÉVALUATION ISSUE DU DECK TECHNIQUE YOUNES":
    "ÉVALUATION REPRODUITE SUR 30 PROMPTS",
  "Source interne : présentation EcoMind Enterprise / eval/results.md. Chiffres à reproduire dans la version finale du code.":
    "Source : eval/results.json et eval/decisions.csv, politique fixe v1, snapshot du 18/11/2026.",
  "87 %": "6 / 6",
  "accuracy du routage": "réponses locales exactes",
  "sur jeu de développement": "calculs et conversions vérifiés",
  "contre 30 dans la baseline": "22 simulations, 0 appel API réel",
  "100 % SIMULATION · aucun appel LLM live mesuré · qualité réelle des réponses non vérifiée.":
    "5 LOCAL, 1 CACHE, 22 LLM simulés, 2 refus. Qualité des réponses LLM non évaluée.",
  "• AIE (2026), Key Questions on Energy and AI : iea.org/reports/key-questions-on-energy-and-ai":
    "Cahier officiel MindShift 3.0, sections 1 à 5 et dictionnaire des données.",
  "• CSO Irlande (07/07/2026), Data Centres Metered Electricity Consumption 2025 : cso.ie":
    "Dataset : master_environmental_dataset.csv. Provenance : docs/dataset_provenance.json.",
  "• Google (2026), Environmental Report : sustainability.google/google-2026-environmental-report":
    "Méthode et limites : docs/ENVIRONMENTAL_METHODOLOGY.md et eval/results.md.",
  "• LiteLLM docs : docs.litellm.ai  |  Portkey : portkey.ai":
    "Concurrence : docs.litellm.ai, portkey.ai/docs et developers.cloudflare.com/ai-gateway.",
  "• Cloudflare AI Gateway docs : developers.cloudflare.com/ai-gateway":
    "Démonstration réelle enregistrée : docs/demo/ecomind-walkthrough.webm.",
  "• MindShift 3.0 : master_environmental_dataset.csv et code du prototype EcoMind":
    "Code : github.com/Younes-Hammami/mindshift-llm-sustainability, feature/ecomind-final.",
  "• Deck technique Younes : EcoMind_Enterprise_MindShift3 (1).pptx (résultats simulés)":
    "Prochain travail : réponses LLM réelles avec une grille d’évaluation indépendante.",
  "Les impacts par requête sont estimés ; les valeurs mondiales concernent tous les data centers, pas seulement l’IA.":
    "Empreintes modélisées. Calcul local et cache exclus du bilan. Aucun gain attribué aux requêtes refusées.",
};
for (const s of records) {
  for (const e of s.elements ?? []) {
    if (!e.text) continue;
    let next =
      changes[e.text] ??
      e.text
        .replaceAll("GreenProof", "AI Model Comparison")
        .replaceAll("WaterTrap", "Environmental Trade-offs")
        .replaceAll("ReboundGuard", "Usage Impact Simulator")
        .replaceAll("EcoReceipt", "AI Usage Report");
    if (next !== e.text) deck.resolve(e.id).text.replace(e.text, next);
  }
}
const { makeSpeakerNotesParagraphs, finalizePresentation } = await import(
  pathToFileURL(path.join(skill, "container_tools/artifact_tool_utils.mjs"))
    .href
);
const notes = {
  1: [
    "Présenter le problème des PME qui utilisent des API LLM.",
    "Cahier officiel MindShift 3.0, sections 1 et 2.",
  ],
  2: [
    "Le contexte concerne les ressources mobilisées par les usages quotidiens des LLM.",
    "Cahier officiel MindShift 3.0, section 1.",
  ],
  3: [
    "Comparer simultanément énergie, carbone et eau avant de recommander une configuration.",
    "Dataset officiel, Mean Combined Energy/Carbon/Water.",
  ],
  6: [
    "Montrer le même changement GPT-5 high vers low en agentique puis en programmation.",
    "tests/test_core.py et src/ecomind/greenproof.py.",
  ],
  7: [
    "Au-delà d’environ 3,34 fois le volume, le gain unitaire disparaît dans cet exemple.",
    "Fonction rebound : Nmax = N0 * E0 / E1.",
  ],
  9: [
    "Les cinq profils sans empreinte restent inconnus. Les 519 doublons sont agrégés.",
    "docs/dataset_provenance.json, SHA256 du CSV et règles de nettoyage.",
  ],
  10: [
    "Les politiques sont isolées par entreprise. Une modification invalide les caches concernés.",
    "src/ecomind/web.py et src/ecomind/storage.py.",
  ],
  11: [
    "Comparer le positionnement sans prétendre avoir réalisé un audit exhaustif des concurrents.",
    "https://docs.litellm.ai/ ; https://portkey.ai/docs/introduction/what-is-portkey ; https://developers.cloudflare.com/ai-gateway/ . Consultés le 06/12/2026.",
  ],
  13: [
    "LOCAL puis CACHE sur 125 x 8. Email simulé. Refus de programmation puis politique avec latence de 90 secondes.",
    "docs/demo/ecomind-walkthrough.webm et DEMO_RECORDING.md.",
  ],
  14: [
    "Le résultat porte sur 28 requêtes servies sur 30. Les deux refus ne comptent pas comme économies. La baisse moyenne des benchmarks indique un compromis de qualité.",
    "eval/results.json : 47.408 Wh contre 596.719 Wh, 92.06 %. Écart moyen -15.93 points, pire -27.00 points. Aucun succès de tâche LLM mesuré.",
  ],
};
for (const [i, slide] of deck.slides.items.entries()) {
  const [cue, sourceNote] = notes[i + 1] ?? [
    "Présenter le contenu et passer à la démonstration lorsque cela aide.",
    "Cahier EcoMind fourni par l’équipe et code du dépôt.",
  ];
  const existing = slide.speakerNotes.text?.trim();
  slide.speakerNotes.text = makeSpeakerNotesParagraphs({
    cues: [...(existing ? [existing] : []), cue],
    sources: [sourceNote],
  });
}
await fs.mkdir(dir, { recursive: true });
for (const [i, slide] of deck.slides.items.entries()) {
  const image = await deck.export({ slide, format: "png", scale: 1 });
  await fs.writeFile(
    path.join(dir, `final-slide-${i + 1}.png`),
    new Uint8Array(await image.arrayBuffer()),
  );
}
await fs.writeFile(
  path.join(dir, "deck-after.json"),
  JSON.stringify(
    (
      await deck.inspect({
        select: "$.slides[*]",
        include: [
          "id",
          "index",
          "elements.id",
          "elements.text",
          "elements.position",
          "elements.style",
        ],
      })
    ).records,
    null,
    2,
  ),
);
const candidate = path.join(dir, "candidate.pptx");
await (await PresentationFile.exportPptx(deck)).save(candidate);
const finalPath = path.join(
  root,
  "docs/presentation/EcoMind_Enterprise_Final_FR.pptx",
);
const sourceBytes = await fs.readFile(source);
const { createHash } = await import("node:crypto");
const result = await finalizePresentation({
  workspaceDir: root,
  candidatePath: candidate,
  finalPath,
  sourcePresentationPath: source,
  pythonExecutable: process.env.RUNTIME_PYTHON,
  integrityValidatorPath: path.join(
    skill,
    "container_tools/inspect_presentation_package_integrity.py",
  ),
  layoutValidatorPath: path.join(
    skill,
    "container_tools/inspect_presentation_layout_geometry.py",
  ),
  layoutArgs: [
    "--expected-slide-size-emu",
    "12191695,6858000",
    "--cover-role",
    "preserve",
  ],
  requiredNativeTableOwnerSlides: [],
  requiredNativeChartOwnerSlides: [],
  fontPolicy: {
    basis: "reference",
    families: ["Aptos"],
    referencePath: source,
    referenceSha256: createHash("sha256").update(sourceBytes).digest("hex"),
  },
  verifyArtifactToolImport: true,
  receiptPath: path.join(dir, "presentation-validation.json"),
});
console.log(JSON.stringify(result));
