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

![Diagram 1 — howto-ai-skills-controlled-code-migration](howto-ai-skills-controlled-code-migration-excalidraw-1.svg)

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
