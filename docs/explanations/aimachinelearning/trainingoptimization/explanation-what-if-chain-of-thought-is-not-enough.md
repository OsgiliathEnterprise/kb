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

*Référence : arXiv:2611.26282 (cs.CL, cs.AI) — What If Chain-of-Thought Is Not Enough?, M. Jansen (nov. 2026). Abstract vérifié contre arxiv_meta.xml le 2026-11-22 ; claims audités contre arxiv.org/html/2611.26282v1. Restructuré par KB Zookeeper le 2026-12-19 (contenu extrait du frontmatter corrompu).*

## Idée centrale

Le papier questionne l'hypothèse selon laquelle le chain-of-thought (CoT) en prompting est le bon mécanisme d'accès au raisonnement des LLM. Il explore la **reprogrammation du processus de raisonnement interne par fine-tuning** plutôt que par prompting, en s'appuyant sur une structure de décision formelle (QOC).

## La méthode QOC (Question–Option–Criteria)

- La méthode **QOC (Question–Option–Criteria)** vient de l'analyse décisionnelle classique (aide à la décision structurée).
- Son application aux LLM a été explorée par la même ligne de travail dans *Increasing AI Explainability by LLM Driven Standard Processes* (arXiv:2511.07083), qui intègre les LLM dans des modèles de décision formalisés comme QOC pour l'explicabilité.
- Positionnement : le papier se situe dans la lignée « prompting → internalisation par fine-tuning » du raisonnement (à comparer au CoT internalisé par RL).

## Quand l'utiliser

- ✅ Pour explorer la **reprogrammation du processus de raisonnement interne** par fine-tuning plutôt que par prompting.
- ✅ Pertinent si l'on cherche des alternatives structurées au CoT plus fiables, interprétables et adaptées à la tâche (aide à la décision).
- ⚠️ Approche préliminaire — pas de benchmark de référence publié.
- ❌ Non adaptée aux tâches où la trace de raisonnement libre est l'objectif même (maths compétitives, code).

## Métadonnées de la fiche arXiv

- Fiche arXiv confirmée en ligne (2026-11-22) : double catégorie **cs.CL + cs.AI**, soumission v1 du 19 nov. 2026, licence **CC BY 4.0** (réutilisation large autorisée).

## Références

- arXiv:2511.07083 — Increasing AI Explainability by LLM Driven Standard Processes (prédécesseur direct de la méthode QOC-LLM) — https://arxiv.org/abs/2511.07083

## Voir aussi

- [[explanation-reasoning-models-sequential-rl-scaling]] (pour comparaison — le CoT internalisé par RL)
