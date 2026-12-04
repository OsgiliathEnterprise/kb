---
title: How to Gate AI Agent Access with ABAC and IAM Tags (AWS Lambda + Claude)
diataxis: How-to Guide
domain: identity-security
topic: authorization
source: DEV.to Tech News
source_url: https://dev.to/dineshgowtham/abac-with-iam-tags-for-secure-claude-ai-agent-access-explained-simply-pnf
date: 2026-12-04
keywords:
- knowledge-base
- authorization
- identity-security
- how-to
---
# How to Gate AI Agent Access with ABAC and IAM Tags (AWS Lambda + Claude)

AI coding assistants running in shared Lambda environments need tight permission controls. This note walks through **Attribute-Based Access Control (ABAC) using IAM tags** as the gate: one well-scoped IAM role replaces a growing forest of static per-project roles, and access is granted only when the *assumed session* carries the right tag.

> Scope note: the [source article](https://dev.to/dineshgowtham/abac-with-iam-tags-for-secure-claude-ai-agent-access-explained-simply-pnf) was AI-assisted (author discloses Groq/GPT OSS 120B); verify every block against AWS docs before production use. The mechanics below are standard IAM ABAC and cross-check with AWS's tag-based policy guidance.

![Session-tag flow: Lambda assumes role, policy condition checks the tag, allow or silent deny](howto-abac-iam-tags-ai-agent-access.svg)

## When to use this pattern

Use ABAC-with-tags instead of one static role per agent when:

- You have **many agents/projects** that need similar-but-different scopes (a new project should be a new tag value, not a cloned IAM role).
- A single buggy or compromised agent instance must not reach data of other projects.
- You want the permission decision to hinge on an attribute the caller *presents at assume time* rather than a hard-coded role name.

The anti-pattern this replaces: `ClaudeCodeAssistantRole`, then `ClaudeCodeAssistantRole2` per project, with permissions copied by hand — where one forgotten S3 bucket permission becomes a security hole.

## Prerequisites

- An AWS account where you can manage IAM roles and policies (SDK v3, TypeScript shown).
- A Lambda function that will run the agent workload.
- `AWS_ACCOUNT_ID` available in the environment for building ARNs.

## Step 1 — Create the base role (or reuse an existing one)

```typescript
import {
  IAMClient,
  CreateRoleCommand,
  TagResourceCommand,
} from "@aws-sdk/client-iam";

const iam = new IAMClient({});

const roleName = "ClaudeAgentBaseRole";
const assumeRolePolicy = {
  Version: "2012-10-17",
  Statement: [
    {
      Effect: "Allow",
      Principal: { Service: "lambda.amazonaws.com" },
      Action: "sts:AssumeRole",
    },
  ],
};

await iam.send(
  new CreateRoleCommand({
    RoleName: roleName,
    AssumeRolePolicyDocument: JSON.stringify(assumeRolePolicy),
    Description: "Base role for Claude agents - permissions are gated by tags",
  })
);
```

The trust policy says Lambda may assume this role. Tagging the *role* itself is optional for ABAC — the tag that matters is the **session tag** passed at `AssumeRole` time; role tags mainly keep the console organized.

## Step 2 — Attach an identifying tag to the role (optional hygiene)

```typescript
await iam.send(
  new TagResourceCommand({
    ResourceArn: `arn:aws:iam::${process.env.AWS_ACCOUNT_ID}:role/${roleName}`,
    Tags: [{ Key: "project", Value: "codeassist" }],
  })
);
```

## Step 3 — Write the tag-condition permission policy

The policy grants access **only if** the request carries `project=codeassist`:

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "AllowClaudeWhenProjectTagMatches",
      "Effect": "Allow",
      "Action": [
        "s3:GetObject",
        "s3:PutObject",
        "logs:CreateLogStream",
        "logs:PutLogEvents"
      ],
      "Resource": [
        "arn:aws:s3:::codeassist-bucket/*",
        "arn:aws:logs:*:*:log-group:/aws/lambda/Claude*:*"
      ],
      "Condition": {
        "StringEquals": {
          "aws:RequestTag/project": "codeassist"
        },
        "ForAllValues:StringEquals": {
          "aws:TagKeys": ["project"]
        }
      }
    }
  ]
}
```

Two conditions doing different jobs:

- `StringEquals` on `aws:RequestTag/project` — the request must carry a tag named `project` with value `codeassist`.
- `ForAllValues:StringEquals` on `aws:TagKeys` — the request must *actually include* the `project` tag (guards against requests that omit it entirely).

Attach it with `PutRolePolicyCommand` (`PolicyName: "ClaudeAgentABACPolicy"`). Key property: **the only thing that can make this policy grant is the correct tag on the assumed session.** Missing or wrong value → policy evaluates to deny → `AccessDenied`.

## Step 4 — Assume the role with the session tag from Lambda

```typescript
import { STSClient, AssumeRoleCommand } from "@aws-sdk/client-sts";

const sts = new STSClient({});
const ROLE_ARN = process.env.CLAUDE_AGENT_ROLE_ARN!;

async function getTaggedCredentials() {
  const command = new AssumeRoleCommand({
    RoleArn: ROLE_ARN,
    RoleSessionName: "ClaudeAgentSession",
    // The crucial piece: attaches the tag to the *assumed* session.
    Tags: [{ Key: "project", Value: "codeassist" }],
    DurationSeconds: 3600, // default; see pitfalls
  });

  const response = await sts.send(command);
  if (!response.Credentials) {
    throw new Error("Failed to obtain temporary credentials");
  }
  return {
    accessKeyId: response.Credentials.AccessKeyId!,
    secretAccessKey: response.Credentials.SecretAccessKey!,
    sessionToken: response.Credentials.SessionToken!,
  };
}

export const handler = async (event: any) => {
  try {
    const creds = await getTaggedCredentials();
    // ... use the temporary credentials for agent workloads
    return { statusCode: 200, body: JSON.stringify({ ok: true }) };
  } catch (err: any) {
    if (err.name === "AccessDeniedException") {
      return { statusCode: 403, body: JSON.stringify({ error: "tag mismatch or missing" }) };
    }
    throw err;
  }
};
```

## The gotcha that trips many engineers

IAM evaluates the condition **on the assumed role session**, not on the original Lambda execution role. If you forget `Tags` in the `AssumeRole` call, the request looks tag-less to the policy and fails *silently* with `AccessDenied` — while the role's attached policy looks perfectly correct. That asymmetry (policy attached, yet denied) is the signature of a missing session tag.

## Pitfalls checklist

- **Forgetting to forward tags** in `AssumeRole` → silent `AccessDenied`.
- **IAM evaluation order:** an explicit deny anywhere wins over any allow — check other policies on the role before debugging "tag matches but still denied".
- **Session duration:** default 1 hour; long-running agent jobs need re-assumption or a longer (account-limited) `DurationSeconds`.
- **Tag limits:** IAM session tags have size/count limits — keep values short.
- The source article's example of passing AWS credentials to the Claude API in headers is illustrative only; use your real auth method (API key, SigV4 wrapper, etc.).

## Debugging workflow

1. **IAM Policy Simulator** — test the policy with/without the tag before deploying.
2. **CloudWatch logs** — log the assumed role ARN and `RoleSessionName`; a denied call still shows which session it was.
3. **Tiny probe script** — assume the role, print the session's effective tags/ARN, then make one scoped S3 call; confirm allow, then remove the tag and confirm deny.

## Why this matters for AI agents specifically

Agents are higher-risk principals than human users: they act at machine speed, their behavior is less predictable, and a compromised or buggy agent instance can fan out quickly. ABAC-with-tags gives you per-project scoping *without* per-project identity sprawl — adding a project is one tag value, retiring one is deleting it — while the principle of least privilege stays enforced at the policy layer rather than in code.

## References

- [ABAC with IAM Tags for Secure Claude AI Agent Access, Explained Simply (DEV.to, source article)](https://dev.to/dineshgowtham/abac-with-iam-tags-for-secure-claude-ai-agent-access-explained-simply-pnf)
- For the broader model comparison (RBAC vs ABAC vs PBAC vs UBAC), see Authorization models explained.
