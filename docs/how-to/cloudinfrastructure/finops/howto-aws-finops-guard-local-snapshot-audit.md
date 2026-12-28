---
title: Run a local, read-only AWS and LLM FinOps audit with aws-finops-guard
diataxis: How-to Guide
domain: cloud-infrastructure
topic: finops
source: DEV.to Tech News
source_url: https://dev.to/gabriel_nio/how-we-cut-30-off-aws-llm-api-bills-in-15-minutes-free-cli-vs-code-extension-137i
date: '2026-12-27'
keywords:
- knowledge-base
- finops
- cloud-infrastructure
- how-to
---
# Run a local, read-only AWS and LLM FinOps audit with aws-finops-guard

The article and its public repository describe `aws-finops-guard` as a Python 3.10+ command-line tool that audits an infrastructure or LLM-spend JSON snapshot locally. The intended trust boundary is important: the snapshot is read-only, and cloud credentials should not be sent to a third party.

## Procedure

1. Clone the repository and run its deterministic demo:

   ```bash
   git clone https://github.com/gabhack/aws-finops-guard.git
   cd aws-finops-guard
   python3 -m aws_finops_guard.cli demo
   ```

2. Use your own snapshot rather than the demo when auditing real usage. The article illustrates fields for EBS volumes, NAT gateways, RDS instances, and LLM workloads, including model name, monthly input/output tokens, cache state, and task complexity.
3. Review the rule categories exposed by the repository README:
   - unattached EBS volumes;
   - legacy `gp2` volumes that may be candidates for `gp3`;
   - idle NAT gateways;
   - missing S3 or DynamoDB VPC Gateway Endpoints;
   - unassociated Elastic IPs;
   - underutilized non-production RDS instances;
   - LLM/Bedrock token waste from model selection and missing prompt caching.
4. Validate every proposed remediation against current AWS documentation and your own cost data before applying it. A rule match is a hypothesis, not proof of savings.

## Example remediation to evaluate

The article includes a Terraform S3 Gateway Endpoint pattern:

```hcl
resource "aws_vpc_endpoint" "s3_gateway" {
  vpc_id              = var.vpc_id
  service_name        = "com.amazonaws.${var.aws_region}.s3"
  vpc_endpoint_type   = "Gateway"
  route_table_ids     = var.private_route_table_ids
}
```

Check the endpoint service name, route tables, and pricing for your region before deployment. The article's headline “30% off” and its pricing claims were not independently verified; the repository README also shows different commercial tier pricing, so this note does not repeat those figures.

## Verification

The repository README corroborates the demo command, Python standard-library scope, read-only audit design, and rule categories. The CLI was not executed here because running an unreviewed third-party repository is not necessary for this note.

## References

- [Original DEV.to article](https://dev.to/gabriel_nio/how-we-cut-30-off-aws-llm-api-bills-in-15-minutes-free-cli-vs-code-extension-137i)
- [aws-finops-guard repository README](https://github.com/gabhack/aws-finops-guard)
