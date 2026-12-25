---
title: Build a Neo4j Virtual Graph ontology over Snowflake data
diataxis: Tutorial
domain: ai-machine-learning
topic: rag
source: DZone AI/ML
source_url: https://dzone.com/articles/neo4j-virtual-graph-snowflake
date: '2026-12-25'
keywords:
- knowledge-base
- rag
- ai-machine-learning
- tutorials
---
# Build a Neo4j Virtual Graph ontology over Snowflake data

This tutorial follows the DZone law-firm experiment: keep relational data in Snowflake, expose a read-only graph view through Neo4j Virtual Graph, store ontology and business rules in a separate regular Aura database, and query them with Aura Agents.

## Architecture

```excalidraw
{
  "type": "drawing",
  "version": 2,
  "source": "https://github.com/excalidraw/excalidraw",
  "elements": [
    {"id": "snowflake", "type": "rectangle", "x": 50, "y": 90, "width": 240, "height": 90, "strokeColor": "#1e1e1e", "backgroundColor": "#c4e0f2", "fillStyle": "solid", "strokeWidth": 2, "text": {"content": "Snowflake\nsource tables stay in place", "fontSize": 14, "fontFamily": 1}},
    {"id": "vg", "type": "rectangle", "x": 390, "y": 90, "width": 260, "height": 90, "strokeColor": "#1e1e1e", "backgroundColor": "#f9e0a3", "fillStyle": "solid", "strokeWidth": 2, "text": {"content": "Neo4j Virtual Graph\nCypher -> SQL, read-only", "fontSize": 14, "fontFamily": 1}},
    {"id": "agent", "type": "rectangle", "x": 750, "y": 90, "width": 240, "height": 90, "strokeColor": "#1e1e1e", "backgroundColor": "#cdeac0", "fillStyle": "solid", "strokeWidth": 2, "text": {"content": "Aura Agents\nquestion answering", "fontSize": 14, "fontFamily": 1}},
    {"id": "ontology", "type": "rectangle", "x": 390, "y": 270, "width": 260, "height": 90, "strokeColor": "#1e1e1e", "backgroundColor": "#d9ccff", "fillStyle": "solid", "strokeWidth": 2, "text": {"content": "Regular Aura DB\nontology + business rules", "fontSize": 14, "fontFamily": 1}},
    {"id": "a1", "type": "arrow", "x": 290, "y": 135, "width": 100, "height": 0, "strokeColor": "#1e1e1e", "backgroundColor": "transparent", "fillStyle": "solid", "strokeWidth": 2, "points": [[0, 0], [100, 0]]},
    {"id": "a2", "type": "arrow", "x": 650, "y": 135, "width": 100, "height": 0, "strokeColor": "#1e1e1e", "backgroundColor": "transparent", "fillStyle": "solid", "strokeWidth": 2, "points": [[0, 0], [100, 0]]},
    {"id": "a3", "type": "arrow", "x": 520, "y": 180, "width": 0, "height": 90, "strokeColor": "#1e1e1e", "backgroundColor": "transparent", "fillStyle": "solid", "strokeWidth": 2, "points": [[0, 0], [0, 90]]}
  ]
}
```

The important property is that there is **no graph copy pipeline** to keep synchronized. Virtual Graph translates Cypher into SQL and pushes it to Snowflake. It is read-only and supports only a subset of Cypher.

## Setup procedure

1. In a Snowflake notebook, run the synthetic data generator. The article's example creates 10 tables and a view such as `V_MATTERS`.
2. In Neo4j Aura, create a Virtual Graph over that schema. Use **Generate with AI** only as a starting model, then review the proposed labels, relationships, and properties.
3. Create a second, empty regular Aura instance for the ontology and rules. Do not try to store the ontology inside the read-only Virtual Graph.
4. Configure separate endpoints and credentials:

   ```bash
   export NEO4J_URI="..."
   export NEO4J_USERNAME="..."
   export NEO4J_PASSWORD="..."
   export ONT_NEO4J_URI="..."
   export ONT_NEO4J_USERNAME="..."
   export ONT_NEO4J_PASSWORD="..."
   ```

5. Start Jupyter in a virtual environment and run `neo4j_ontology_virtual_graph.ipynb` from top to bottom. The article warns that the notebook's reset option can wipe the ontology database; use an empty or throwaway instance.
6. In Aura, create a private agent on the Virtual Graph, import the generated JSON configuration, and evaluate the 13-question test set by checking facts rather than prose style.

## Query pattern and Cypher limits

A business rule can remain in the ontology while its thresholds are passed as query parameters:

```cypher
MATCH (m:Matter)
WHERE m.status = 'Open'
  AND m.oldestUnbilledDays > $minAgeDays
  AND m.pctOfBudget > $minPctBudgetPercent
  AND (m.daysSinceLastBill IS NULL OR m.daysSinceLastBill > $minDaysSinceBill)
RETURN m.matterId AS matter, m.unbilledWip AS unbilledWip
```

The experiment found that `OPTIONAL MATCH` and variable-length paths such as `*1..4` were rejected, while bounded directed patterns such as `{1,4}` worked. The conflicts check was therefore rewritten as fixed-length queries assembled in Python.

## Verification and caveats

The article reports 15 syntax probes, 21 ontology/data count checks, 48 automated checks overall, and 13 correct agent answers in its synthetic experiment. Treat those as experiment results, not a production benchmark.

Before adopting the pattern, account for these limits:

- Virtual Graph is a paid service and requires a second regular Aura database for ontology and rules.
- The agent receives a copied snapshot of rule text and thresholds; regenerate it after ontology changes.
- The example view uses a fixed date, and the experiment is small. Measure pushed-down SQL cost and performance on real table sizes.
- Keep business definitions in reviewed templates, not model-written Text-to-Cypher at runtime.

## References

- [DZone: A Law-Firm Ontology and AI Agent Over Snowflake With Neo4j Virtual Graph](https://dzone.com/articles/neo4j-virtual-graph-snowflake)
- [Neo4j Virtual Graph documentation](https://neo4j.com/docs/virtual-graph/)
- [Experiment source code](https://github.com/VeryFatBoy/neo4j/tree/main/neo4j-virtual-graph-ontology)
