---
title: Compute the blast radius of AI code edits
diataxis: How-to Guide
domain: ai-machine-learning
topic: agent-architecture
source: DZone
source_url: https://feeds.dzone.com/link/23558/17578019/blast-radius-ai-code-edits
date: '2026-12-29'
keywords:
- knowledge-base
- agent-architecture
- ai-machine-learning
- how-to
---
# Compute the blast radius of AI code edits

**Blast radius** is the set of code, tests, and behaviors that can be affected by a change. Direct impact comes from code referencing the changed symbol; transitive impact comes through direct dependents. **Diff size is not blast radius:** a one-line shared-helper edit can affect more scenarios than a large leaf-file edit.

![Reverse dependency traversal for an AI code edit](howto-compute-ai-code-blast-radius.svg)

## Build a directed, labeled property multigraph

Nodes can be files, classes, functions, methods, tests, and scenarios. Edges are labeled `calls`, `imports`, `inherits`, `tested_by`, `uses_fixture`, and similar relationships. The article draws each edge from a dependent to the thing it depends on; blast radius therefore requires traversing those edges **backward** to find who depends on the seed.

Keep parallel edges when they carry different meanings. For example, `auth.steps.ts` can both import and call `LoginPage`, and a feature can be tested by `LoginPage.submit()`. Node properties can include path, line range, kind, and tags.

For a sparse code graph, use adjacency lists rather than an adjacency matrix: approximately `O(V + E)` storage instead of `O(V²)`. Maintain both:

- **Forward:** `node → what it depends on`.
- **Reverse:** `node → what depends on it`, which is the index used for blast radius.

Hash maps can map file paths and symbol names to node IDs; an inverted token index supports keyword or semantic lookup. Average lookup is `O(1)`.

## Calculate with reverse BFS

Use the changed files or symbols from a Git diff as seeds. A queue, visited/depth map, and reverse adjacency list produce direct dependents before transitive dependents. The article's illustrative Python is:

```python
from collections import defaultdict, deque
from typing import Literal, TypedDict

NodeId = str
EdgeKind = Literal["calls", "imports", "inherits", "tested_by"]

class Edge(TypedDict):
    to: NodeId
    kind: EdgeKind

# reverse adjacency list: node -> nodes that depend on it
dependents: defaultdict[NodeId, list[Edge]] = defaultdict(list)

def blast_radius(seeds: list[NodeId], max_depth: int) -> dict[NodeId, int]:
    depth: dict[NodeId, int] = {s: 0 for s in seeds}
    queue = deque(seeds)

    while queue:
        node = queue.popleft()
        d = depth[node]
        if d == max_depth:
            continue

        for edge in dependents.get(node, []):
            if edge["to"] not in depth:
                depth[edge["to"]] = d + 1
                queue.append(edge["to"])

    return depth
```

The result maps reached nodes to distance from the seeds; seed nodes have distance zero. A visited set handles cycles. A depth limit keeps the result useful. Traversal cost is `O(V' + E')` for the nodes and edges actually reached, not necessarily the whole codebase.

Filter the result by node properties to produce:

- impacted files and symbols;
- tests to re-run (`kind = scenario`, or relevant `tested_by` edges);
- impacted code with no test coverage (unverified risk);
- reviewers or owners to notify, ranked by distance and number of paths.

For incremental maintenance, persist the graph in SQLite with indexed node/edge tables or a graph database. Replace only changed files' nodes and edges, using per-file content hashes to identify stale entries.

## Treat the result as a lower bound

Static graphs miss runtime and external behavior:

1. **Dynamic dispatch and string matching:** Cucumber feature text can match a step definition by regex at runtime without an import or call edge.
2. **Shared mutable state:** fixtures, constants, and test data can couple code that does not import each other.
3. **External systems:** API contracts and environment configuration affect consumers outside the repository.
4. **Environment differences:** behavior can differ between test and production environments.

The article explicitly says it has not verified the internals of a particular repository's graph tool. The algorithm above is its proposed design, not evidence that any existing tool is complete or that its results are a guarantee.

## References

- [DZone: How AI Assistants Can Measure the Blast Radius of Code Edits](https://dzone.com/articles/blast-radius-ai-code-edits)
- [Assigned DZone feed link](https://feeds.dzone.com/link/23558/17578019/blast-radius-ai-code-edits)
