---
title: Run a controlled code migration with narrow AI skills
diataxis: How-to Guide
domain: developer-tools-practices
topic: ai-coding-agents
source: DZone AI/ML
source_url: https://dzone.com/articles/code-migration-using-ai-skills
date: '2026-12-25'
keywords:
- knowledge-base
- ai-coding-agents
- developer-tools-practices
- how-to
---
# Run a controlled code migration with narrow AI skills

A platform or language migration is a controlled engineering process, not a request to rewrite an entire repository in one prompt. Use narrow skills with explicit inputs, constraints, outputs, and verification gates.

## Pipeline

```excalidraw
{
  "type": "drawing",
  "version": 2,
  "source": "https://github.com/excalidraw/excalidraw",
  "elements": [
    {"id": "inventory", "type": "rectangle", "x": 40, "y": 100, "width": 210, "height": 90, "strokeColor": "#1e1e1e", "backgroundColor": "#c4e0f2", "fillStyle": "solid", "strokeWidth": 2, "text": {"content": "1. Inventory\ndependencies + contracts", "fontSize": 14, "fontFamily": 1}},
    {"id": "skills", "type": "rectangle", "x": 310, "y": 100, "width": 210, "height": 90, "strokeColor": "#1e1e1e", "backgroundColor": "#f9e0a3", "fillStyle": "solid", "strokeWidth": 2, "text": {"content": "2. Narrow AI skills\nbounded transformations", "fontSize": 14, "fontFamily": 1}},
    {"id": "tests", "type": "rectangle", "x": 580, "y": 100, "width": 210, "height": 90, "strokeColor": "#1e1e1e", "backgroundColor": "#d9ccff", "fillStyle": "solid", "strokeWidth": 2, "text": {"content": "3. Behavioral checks\ntests + static analysis", "fontSize": 14, "fontFamily": 1}},
    {"id": "review", "type": "rectangle", "x": 850, "y": 100, "width": 230, "height": 90, "strokeColor": "#1e1e1e", "backgroundColor": "#cdeac0", "fillStyle": "solid", "strokeWidth": 2, "text": {"content": "4. Review + staged rollout\nno automatic apply", "fontSize": 14, "fontFamily": 1}},
    {"id": "a1", "type": "arrow", "x": 250, "y": 145, "width": 60, "height": 0, "strokeColor": "#1e1e1e", "backgroundColor": "transparent", "fillStyle": "solid", "strokeWidth": 2, "points": [[0, 0], [60, 0]]},
    {"id": "a2", "type": "arrow", "x": 520, "y": 145, "width": 60, "height": 0, "strokeColor": "#1e1e1e", "backgroundColor": "transparent", "fillStyle": "solid", "strokeWidth": 2, "points": [[0, 0], [60, 0]]},
    {"id": "a3", "type": "arrow", "x": 790, "y": 145, "width": 60, "height": 0, "strokeColor": "#1e1e1e", "backgroundColor": "transparent", "fillStyle": "solid", "strokeWidth": 2, "points": [[0, 0], [60, 0]]}
  ]
}
```

## 1. Build an inventory

Start with services, entry points, database connections, API dependencies, configuration, deployment resources, and tests. A lightweight scanner can seed that inventory:

```python
from pathlib import Path
import re

ROOT = Path("src")
patterns = {
    "database": re.compile(r"jdbc:|sqlalchemy|create_engine|DataSource"),
    "http": re.compile(r"RestTemplate|WebClient|requests\.|fetch\("),
    "config": re.compile(r"process\.env|os\.environ|@Value"),
}

for path in ROOT.rglob("*"):
    if not path.is_file():
        continue
    try:
        content = path.read_text(errors="ignore")
    except OSError:
        continue
    matches = [name for name, pattern in patterns.items() if pattern.search(content)]
    if matches:
        print(f"{path}: {', '.join(matches)}")
```

This is a starting map, not a dependency analyzer. Add ownership, criticality, and contract information before giving it to an agent.

## 2. Give each skill a bounded job

A database skill might receive the source schema, constraints, queries, transaction boundaries, and target standards. It should return converted code, unsupported patterns, and behavioral tests. An API skill should receive OpenAPI or protobuf contracts plus authentication, error, retry, timeout, pagination, and compatibility requirements.

If a source behavior has no direct target equivalent, the skill must flag it for engineering review instead of inventing a replacement.

## 3. Verify behavior

For data access, compare results and transaction behavior on representative data. For APIs, use contract tests based on the existing contract rather than tests generated only from the new implementation. For infrastructure, inspect the plan before applying it:

```bash
terraform fmt -check
terraform validate
terraform plan -out=migration.plan
```

Review the plan for resource replacement, public exposure, permission expansion, data loss, and unexpected cost.

## 4. Preserve configuration and secret boundaries

Map configuration keys to target templates, but pass secret references rather than secret values:

```yaml
source:
  DATABASE_URL: target.database.connection_string
  REQUEST_TIMEOUT_MS: target.http.timeout
  AUTH_ISSUER: target.identity.issuer
  API_SECRET: secret-manager://service/api-key
```

Verify that every setting is consumed and that no secret is copied into source, logs, fixtures, or generated infrastructure.

## 5. Measure completed work

Track inventoried components, passing contract/regression tests, completed data comparisons, reviewed infrastructure plans, resolved unmapped behavior, and rehearsed rollback procedures. Lines converted and files generated are not completion metrics. Move one bounded service at a time and keep engineers in the approval loop.

## References

- [DZone: Code Migration Using AI Skills](https://dzone.com/articles/code-migration-using-ai-skills)
- [Terraform: Validate and plan](https://developer.hashicorp.com/terraform/cli/commands/validate)
- [Terraform: Plan](https://developer.hashicorp.com/terraform/cli/commands/plan)
