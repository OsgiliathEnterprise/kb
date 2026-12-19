---
title: What If Chain-of-Thought Is Not Enough?
diataxis: Explanation
domain: ai-machine-learning
topic: training-optimization
source: 'arXiv: What If Chain-of-Thought Is Not Enough? (arXiv:2611.26282)'
source_url: https://arxiv.org/abs/2611.26282
date: '2026-12-19'
keywords:
- knowledge-base
- training-optimization
- ai-machine-learning
- explanations
---
# What If Chain-of-Thought Is Not Enough?

*Référence : arXiv:2611.26282 (cs.CL, cs.AI) — What If Chain-of-Thought Is Not Enough?, Marc Jansen (University of Applied Sciences Ruhr West), v1 du 19 nov. 2026, licence CC BY 4.0. Abstract et tableaux de résultats vérifiés contre arxiv.org/html/2611.26282v1 par KB Zookeeper le 2026-12-19.*

## Idée centrale

Le papier questionne l'hypothèse selon laquelle le chain-of-thought (CoT) en prompting est le bon mécanisme d'accès au raisonnement des LLM. Il explore la **reprogrammation du processus de raisonnement interne par fine-tuning** plutôt que par prompting : au lieu d'élucider du CoT, on entraîne le modèle à suivre **QOC (Question–Option–Criteria)** comme modèle de pensée interne. Hypothèse centrale : la qualité du raisonnement dépend autant de la *forme* de la structure de raisonnement interne que de la taille ou du prompting.

## La méthode QOC (Question–Option–Criteria)

- QOC vient de l'analyse décisionnelle classique : *design-space analysis* (MacLean et al., HCI 1991). Son application aux LLM avait été explorée dans *Increasing AI Explainability by LLM Driven Standard Processes* (arXiv:2511.07083).
- Procédure imposée au modèle : formuler la **question** décisionnelle → énumérer les **options** concurrentes → extraire les **critères** d'évaluation → pondérer chaque critère → noter chaque option sur chaque critère → multiplier poids × score par paire option-critère → sommer par critère → recommander l'option au score total le plus élevé.
- Intérêt pour l'auditabilité : la structure intermédiaire (poids, scores, produits pondérés, sommes) est inspectable et vérifiable calcul par calcul — d'où la métrique d'**internal consistency** du papier.
- Pipeline d'entraînement : tâches décisionnelles **synthétiques** (générées par un modèle open-weights fort) → agent QOC par prompt (routine fixe) → construction d'artefacts → exemples de **SFT** où le bloc QOC est injecté dans le thinking block et la réponse finale dans l'answer. Le modèle est encouragé à *internaliser* QOC comme processus de pensée, pas à imiter des sorties isolées.

## Les trois générations de modèles

| Génération | Sortie |
|---|---|
| G1 | Cœur décisionnel QOC seul ; renvoie uniquement la meilleure option |
| G2 | QOC + couche d'interprétation : la structure QOC est réinjectée dans le LLM pour produire une réponse naturaliste |
| G3 | QOC + enrichissement statistique (indicateurs de dispersion type écart-type sur les options proches) + interprétation |

## Résultats vérifiés (Qwen3.5 fine-tunés, 0.8B→27B)

- **Internal consistency** (100 questions multi-domaines, calculs QOC corrects de bout en bout) : 0.8B : 2/100 (96,25 % d'erreurs au niveau option) ; 2B : 15/100 ; 4B : 65/100 (~89 % d'options correctes) ; 9B : 87/100 ; 27B : **95/100** (~99 % d'options correctes). Conclusion : QOC devient fiable seulement au-delà de ~4B — les structures internes profondes ne bénéficient pas également à toutes les tailles.
- **Qualité perçue (LLM-as-a-Judge, Gemini Flash Lite 3.1, test binomial exact bilatéral p=0.05, 100 jugements/paire)** : chaque modèle QOC bat significativement son modèle de base à taille égale — 98/100 pour 0.8B, 87/100 pour 2B, 82/100 pour 4B, 79/100 pour 9B, 61/100 pour 27B. Les gains sont donc les plus forts pour les petits modèles.
- **Comparaisons croisées** : 4B-QOC est préféré 81 fois au 9B base (significatif) et 2B-QOC 66 fois au 4B base (significatif) ; mais 9B-QOC vs 27B base (53) et 4B-QOC vs 27B base (49) ne diffèrent pas de l'égalité — le fine-tuning QOC ne compense pas ~2× de paramètres face aux très gros modèles de base. Les tout petits QOC (0.8B/2B) restent significativement perdants contre les grosses bases.

## Quand l'utiliser

- ✅ Pour la **reprogrammation du processus de raisonnement interne** par fine-tuning plutôt que prompting, notamment sur tâches d'aide à la décision avec exigences d'explicabilité/commerces de trade-offs auditables.
- ✅ Cas d'usage intéressant : **petits modèles** (≤4B) — le fine-tuning QOC donne les gains les plus robustes (82–98 % de préférence vs base).
- ⚠️ Approche préliminaire — benchmark maison de 100 questions, pas de benchmark de référence publié ; juge unique (Gemini Flash Lite 3.1).
- ❌ Inadaptée sous ~4B pour la consistance des calculs internes ; ❌ non adaptée aux tâches où la trace de raisonnement libre est l'objectif même (maths compétitives, code).

## Métadonnées de la fiche arXiv

- Fiche confirmée en ligne : double catégorie **cs.CL + cs.AI**, soumission v1 du 19 nov. 2026, licence **CC BY 4.0** (réutilisation large autorisée).

## Références

- arXiv:2611.26282 — What If Chain-of-Thought Is Not Enough? — https://arxiv.org/abs/2611.26282
- arXiv:2511.07083 — Increasing AI Explainability by LLM Driven Standard Processes (prédécesseur direct de la méthode QOC-LLM) — https://arxiv.org/abs/2511.07083
- MacLean et al. (1991), Questions, options, and criteria: elements of design space analysis, Human–Computer Interaction 6(3-4) — fondement QOC
- Lignée prompting→internalisation : CoT (Wei et al., NeurIPS 2022), zero-shot CoT (Kojima et al.), STaR (Zelikman et al.), distillation step-by-step (Hsieh et al., arXiv:2305.02301)

## Voir aussi

- [[explanation-reasoning-models-sequential-rl-scaling]] (pour comparaison — le CoT internalisé par RL)
