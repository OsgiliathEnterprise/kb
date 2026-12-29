---
title: Sector Zero Local Agent Simulation Architecture
diataxis: Explanation
domain: gamedev
topic: agent-simulation
source: DEV.to Tech News
source_url: https://dev.to/gorbenborgenmaker/i-locked-6-local-llm-agents-in-a-25d-bunker-with-finite-food-and-permadeath-no-cloud-apis-5f5e
date: '2026-12-29'
keywords:
- knowledge-base
- agent-simulation
- gamedev
- explanations
---
# Sector Zero Local Agent Simulation Architecture

Sector Zero is a small simulation in which six local LLM agents occupy a 2.5D bunker with finite food and permadeath. The source repository separates local language-model dialogue from deterministic game state, pathfinding, and economy rules. No cloud API is required.

![Sector Zero simulation components](explanation-sector-zero-agent-simulation.svg)

## Runtime stack

The article lists Python, FastAPI, WebSocket, SQLite in WAL mode, and a vanilla JavaScript client. Rendering uses Canvas2D with `OffscreenCanvas` and procedural textures. The default model is local `qwen3.5:9b` through Ollama, but the architecture does not depend on one model family.

Start it with:

```bash
git clone https://github.com/AndreyBelenko/SectorZero.git && cd SectorZero
pip install -r requirements.txt
ollama pull qwen3.5:9b
python main.py
```

Then open `http://localhost:8000` and create a server with an action such as `start_server`. The article describes an interactive WebSocket session with agent actions and simulation updates.

## Separate utility AI from dialogue

The simulation uses utility AI for agent decisions and A* for pathfinding. The language model handles dialogue and narrative choices, but it is not the sole authority for movement or resource accounting. The article shows asynchronous fallback behavior when the model is unavailable, intended to avoid freezing the simulation loop.

Food and inventory changes pass through a double-entry ledger. The client sanitizer strips control tags, JSON structures, and internal identifiers before displaying model output. This is a display boundary; it does not replace server-side authorization or state validation.

## Other mechanics

- Day and night filters change visibility and agent perception; the article describes a 45% threshold.
- Airlocks automatically deposit food but require manual return for retrieval.
- Permadeath and finite resources make model errors consequential to the run, but deterministic state rules remain necessary to keep the game coherent.

## References

- [DEV.to architecture article](https://dev.to/gorbenborgenmaker/i-locked-6-local-llm-agents-in-a-25d-bunker-with-finite-food-and-permadeath-no-cloud-apis-5f5e)
- [Sector Zero source repository](https://github.com/AndreyBelenko/SectorZero)
