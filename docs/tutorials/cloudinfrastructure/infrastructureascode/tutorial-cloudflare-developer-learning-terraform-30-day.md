---
title: 'Cloudflare Developer Learning Terraform: What Carries Over, What''s New, and
  a 30-Day Plan'
diataxis: Tutorial
domain: cloud-infrastructure
topic: infrastructure-as-code
source: DEV.to Tech News
source_url: https://dev.to/switchbyskill/cloudflare-developer-learning-terraform-what-carries-over-whats-new-30-day-plan-1m8o
date: 2026-12-04
keywords:
- knowledge-base
- infrastructure-as-code
- cloud-infrastructure
- tutorials
---
# Cloudflare Developer Learning Terraform: What Carries Over, What's New, and a 30-Day Plan

**Goal:** Learn Terraform starting from the habits of an experienced Cloudflare API/`wrangler` developer — map what you already know onto HCL, learn the genuinely new concepts (state, idempotence, dependency graph), avoid the classic pitfalls, and follow a week-by-week plan with mini-projects.

## Part 1 — What carries over

| Cloudflare habit / concept | Terraform equivalent | Why it matters |
| --- | --- | --- |
| **Declarative resource definition** — you describe *what* you want (e.g., a DNS record) and the platform enforces it | **Resource blocks**: `resource "cloudflare_record" "example" { … }` | Both avoid imperative scripting; the engine reconciles state |
| **Zone-level thinking** — you always work inside a zone (domain) | Most Cloudflare resources require the **`zone_id`** attribute, often fetched via `data "cloudflare_zones"` | Same scoping model; you still need to resolve the zone ID |
| **API token scopes** — limit tokens to specific permissions | Provider config uses the same token: `api_token = var.cloudflare_api_token` | No change in security model; pass the token as a variable |
| **Versioned API endpoints** (`v4`) | The provider pins a Cloudflare API version internally; you should pin the **provider version** in `required_providers` | Guarantees consistent behavior across runs |
| **JSON/YAML payloads** — hand-crafted request bodies | **HCL is a superset of JSON**; complex fields can embed raw JSON: `json = jsonencode({...})` | You can still write JSON-shaped data inside HCL |
| **Testing with `curl` or `wrangler`** | `terraform plan` (dry-run) and `terraform apply -target=…` for focused changes | A safe preview before any mutation |
| **Env vars for secrets** — `CF_API_TOKEN` | Same env var works; Terraform also reads **`TF_VAR_*`** variables automatically | No new secret-handling workflow needed |
| **Naming conventions** (kebab/snake) | Resource names must be **snake_case**, unique within a module | Minor syntax shift, same mental model |

## Part 2 — Side-by-side: one DNS A record, two ways

**Cloudflare API (curl):**

```bash
curl -X POST "https://api.cloudflare.com/client/v4/zones/<ZONE_ID>/dns_records" \
     -H "Authorization: Bearer $CF_API_TOKEN" \
     -H "Content-Type: application/json" \
     --data '{
       "type": "A",
       "name": "app.example.com",
       "content": "203.0.113.42",
       "ttl": 3600,
       "proxied": false
     }'
```

**Terraform:**

```hcl
resource "cloudflare_record" "app_a" {
  zone_id = data.cloudflare_zones.example.id
  name    = "app"
  type    = "A"
  value   = "203.0.113.42"
  ttl     = 3600
  proxied = false
}
```

What changed and why:

1. **State management** — Terraform stores the record's ID in its state file, enabling drift detection and safe updates. The curl approach is stateless; you track IDs manually.
2. **Idempotence** — re-running `terraform apply` never creates duplicates; it sees the existing resource and updates only if needed. Curl would create a duplicate unless you first `GET` and compare.
3. **Dependency graph** — Terraform fetches the zone ID via a `data` source (`data.cloudflare_zones.example`) and wires it into the resource automatically. In curl you paste the ID by hand.
4. **Plan preview** — `terraform plan` shows exact changes before they happen. No equivalent exists with raw API calls.

## Part 3 — Other new concepts

| Terraform feature | Cloudflare equivalent (or none) | Practical impact |
| --- | --- | --- |
| **Modules** — reusable, versioned resource collections | None; copy-paste snippets | DRY code, easy team sharing |
| **Backend** — remote state (S3+DynamoDB lock, Terraform Cloud, Workers KV) | No built-in state store | Collaboration, locking, history |
| **Provisioners** — run scripts after creation | A separate CI step | Use sparingly for edge cases |
| **Workspaces** — multiple logical instances (dev/prod) of one config | Separate zones or tokens | Environment segregation without code duplication |
| **Expressions & functions** (`lookup`, `join`, `cidrsubnet`) | Limited API templating | Complex computation inside HCL |

## Part 4 — Seven common pitfalls

1. **Forgetting `terraform init` after adding a provider** → "provider not found" errors (plugins aren't downloaded).
2. **Hard-coding IDs** — zone/record IDs differ between accounts; use `data` sources or variables.
3. **State file leakage** — committing `terraform.tfstate` exposes tokens and resource IDs; use a remote backend + `.gitignore`.
4. **`count` vs `for_each` confusion** — `count` gives indexed resources; `for_each` keys off map/set values and preserves meaningful names. Pick deliberately to keep plan output readable.
5. **Applying without a plan** — skipping `terraform plan` can surprise you with bulk deletions, especially when a required attribute (e.g., `zone_id`) is mis-referenced.
6. **Wrong provider version** — new releases may deprecate arguments (e.g., `value` vs `content`); pin the version in `required_providers` to keep CI stable.
7. **Neglecting `depends_on`** — dependencies are usually inferred, but external data sources (a script that creates a zone) need explicit `depends_on` to avoid races.

## Part 5 — The 30-day plan

### Week 1 — Foundations
1. Install Terraform (`brew install terraform` or package manager); verify with `terraform version`.
2. Minimal project: `main.tf` with the Cloudflare provider block, token from an environment variable.
3. Run `terraform init`, `plan`, `apply` on a **single DNS A record** (the example above).
4. **Mini-project:** reusable module `dns_record` accepting `name`, `type`, `value`, `ttl`; create three records for `app`, `api`, `www`.

### Week 2 — State & Collaboration
1. Set up a remote backend (Terraform Cloud free tier, or S3 + DynamoDB lock).
2. Migrate local state: `terraform init -migrate-state`.
3. Add a staging environment with workspaces: `terraform workspace new staging`.
4. **Mini-project:** mirror production DNS records into the staging workspace via variables that switch zones; verify `terraform plan` shows only the differences.

### Week 3 — Advanced Resources & Modules
1. Manage page rules, firewall rules, and Workers scripts (`cloudflare_page_rule`, `cloudflare_firewall_rule`, `cloudflare_worker_script`).
2. Use `for_each` to manage a list of firewall rules from a variable map.
3. Write a root module calling sub-modules: `dns`, `firewall`, `workers`.
4. **Mini-project:** deploy a Worker returning a JSON health check, attach it to a route, and protect the route with a firewall rule allowing only your IP range.

### Week 4 — Automation & Best Practices
1. CI pipeline (GitHub Actions): `terraform fmt` → `terraform validate` → `terraform plan -out=plan.out` → `terraform apply plan.out`.
2. Policy-as-code: Sentinel or custom `terraform validate` checks enforcing naming conventions.
3. Drift detection run: `terraform plan -detailed-exitcode`; reconcile out-of-band dashboard changes.
4. **Capstone:** one repository with version-pinned provider, remote backend, workspaces (dev/staging/prod), and a CI pipeline promoting dev → staging → prod after manual approval.

## Part 6 — FAQ highlights

**Zone ID without hard-coding?** Use a data source:

```hcl
data "cloudflare_zones" "example" {
  filter {
    name = "example.com"
  }
}
```

Then reference `data.cloudflare_zones.example.zones[0].id`.

**Adopting existing resources without recreating them?** Import, then add the matching block:

```bash
terraform import cloudflare_record.my_record <ZONE_ID>/<RECORD_ID>
```

## References

- [Cloudflare developer learning Terraform: what carries over, what's new, 30-day plan](https://dev.to/switchbyskill/cloudflare-developer-learning-terraform-what-carries-over-whats-new-30-day-plan-1m8o) (DEV.to, source article)
- Related KB notes in this topic: howto-terraform-deploy-across-all-projects-accounts-subscriptions.md, howto-terraform-cicd-aws-codecommit-codebuild.md
