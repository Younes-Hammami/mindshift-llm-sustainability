param([Parameter(Mandatory=$true)][string]$OutputDirectory)
Add-Type -AssemblyName System.Speech
New-Item -ItemType Directory -Force -Path $OutputDirectory | Out-Null
$segments = @(
"Voici EcoMind Enterprise. Le manager compare deux configurations sur le même instantané officiel. La candidate respecte les seuils de cette tâche et réduit les impacts estimés. La recommandation combine qualité, rapidité et environnement.",
"Le manager choisit les configurations autorisées, la tolérance de qualité et le temps de réponse maximal. La politique enregistrée encadre immédiatement les recommandations des employés.",
"L’employé décrit une tâche : rédiger un court email. EcoMind analyse le prompt par des règles locales, sans appel à une intelligence artificielle. Il identifie la catégorie, la complexité et la longueur, puis recommande une configuration autorisée. Aucun email n’est généré.",
"Énergie, carbone et eau sont comparés à la référence, avec la date utilisée. EcoMind recommande ; il n’exécute pas le modèle. Ces réductions sont potentielles et modélisées."
)
$speaker = New-Object System.Speech.Synthesis.SpeechSynthesizer
$speaker.SelectVoice('Microsoft Hortense Desktop')
$speaker.Rate = 1
for ($i=0; $i -lt $segments.Count; $i++) {
  $speaker.SetOutputToWaveFile((Join-Path $OutputDirectory "segment-$i.wav"))
  $speaker.Speak($segments[$i])
  $speaker.SetOutputToNull()
}
$speaker.Dispose()
