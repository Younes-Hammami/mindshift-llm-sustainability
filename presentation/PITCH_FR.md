# Pitch français — 7 minutes maximum

**Yasmine Affes · Younes Hammami**

Ouvrir EcoMind_Pitch_FR.html avec la vidéo dans ../demo/. Vérifier le son avant le passage. Le bouton Démarrer lance un minutage continu : sept diapositives pendant 315 secondes, vidéo pendant 75 secondes, conclusion pendant 30 secondes. Les pages avancent automatiquement ; aucun changement manuel de durée pendant le pitch. Le PDF contient les mêmes pages et une image de secours pour la vidéo. Les textes ci-dessous sont des notes orales : répéter pour tenir chaque créneau et utiliser les secondes restantes comme marge de transition.

## 00:00–00:40 — Présentation

Bonjour, nous sommes Yasmine Affes et Younes Hammami. EcoMind Enterprise pose une question simple : quelle configuration suffit pour le besoin de l’entreprise ? Notre prototype compare les configurations du dataset officiel et aide l’employé à choisir une option autorisée. Il peut aussi recommander de ne pas utiliser de LLM. Nous conservons le moteur scientifique existant dans une interface simplifiée. Le périmètre est clair : recommander avant utilisation, sans générer de réponse au prompt.

## 00:40–01:20 — Besoin

Un calcul, un email court et une tâche exigeante ne demandent pas toujours les mêmes ressources. Mais choisir uniquement la plus petite empreinte serait insuffisant : qualité et temps de réponse comptent aussi. EcoMind cherche une option proportionnée sous contraintes. Un calcul peut relever d’un outil déterministe. Pour les autres tâches, nous examinons les configurations autorisées. Si aucune ne convient ou si les données manquent, nous le disons explicitement, sans forcer la recommandation.

## 01:20–02:00 — Deux rôles

Le manager compare deux configurations pour une tâche. Sa politique fixe les modèles approuvés, la tolérance de qualité, la latence et la priorité environnementale. L’employé décrit son besoin dans AI Model Advisor. Des règles locales estiment catégorie, complexité et longueur de sortie. Le résultat explique le choix d’une configuration ou d’un outil. Rôle et entreprise proviennent de la session serveur : l’employé ne peut modifier ni la politique ni son entreprise.

## 02:00–02:50 — Données et méthode

Le CSV officiel est notre seule source scientifique : près de soixante mille observations et quatre-vingt-deux configurations. Le nettoyage combine les doublons et conserve les inconnues. Chaque comparaison utilise la même date et longueur de sortie, avec un repli maximal de sept jours. Les candidats doivent satisfaire les benchmarks pertinents, la latence et disposer d’empreintes connues pour les trois ressources. Le conseiller minimise ensuite la priorité environnementale parmi les éligibles. Ces profils ne mesurent pas une requête réelle et ne garantissent pas sa réussite.

## 02:50–03:35 — Innovation et architecture

GreenProof vérifie qualité et latence avant la réduction d’impact. WaterTrap signale quand un indicateur baisse mais qu’un autre augmente. ReboundGuard montre quand une hausse d’usage annule le bénéfice par requête. Le navigateur communique avec FastAPI ; classification locale et profils scientifiques appliquent une politique stockée par entreprise. Sessions, mots de passe hachés et contrôles d’accès sont conservés. Aucun appel LLM ni aucune clé de fournisseur ne sont nécessaires. Notre innovation porte sur la décision et ses compromis visibles.

## 03:35–04:30 — Évaluation

Sur trente prompts de développement : six outils conseillés, vingt-deux configurations recommandées, deux cas sans modèle éligible. Les vingt-deux choix respectent autorisations et critères. La classification correspond aux labels, mais leurs auteurs sont communs aux règles : ce n’est pas une validation indépendante. Sur les vingt-deux paires comparables, le scénario conseillé représente environ quarante-sept wattheures contre quatre-cent-soixante-huit pour la référence : près de quatre-vingt-dix pour cent de réduction potentielle, jamais réalisée. L’écart moyen de benchmark, moins seize points environ, expose un compromis permis par la politique. Aucun succès de réponse générée n’est mesuré.

## 04:30–05:15 — Valeur et limites

La valeur visée : une politique commune, un choix proportionné et des preuves consultables avant utilisation. L’adoption reste une hypothèse à tester, sans traction commerciale revendiquée. La suite demandera des prompts indépendants et multilingues, des tests de sensibilité et des observations d’usage. Aujourd’hui, notre prototype à deux pages conserve authentification et calculs reproductibles. La démonstration montre le parcours complet : comparaison du manager, politique, analyse locale du besoin d’un employé et rapport d’impact potentiel. Nous allons regarder la capture réelle, narrée en français.

## 05:15–06:30 — Vidéo

Lire EcoMind_Demo_FR.mp4, sans commentaire supplémentaire. La capture réelle et la narration française durent 75 secondes. Le texte exact est dans demo/NARRATION_FR.md. La voix est une synthèse française ; les résultats à l’écran viennent de l’application et du dataset officiel.

## 06:30–07:00 — Conclusion et transitions

EcoMind fait commencer la sobriété par le choix : éviter un LLM quand un outil suffit, sinon recommander une configuration autorisée sur des preuves comparables. Qualité, rapidité, énergie, carbone et eau restent visibles. Nous recommandons sans exécuter et présentons des réductions potentielles, jamais des gains réalisés. Le code, les tests et les supports sont disponibles. Merci.
