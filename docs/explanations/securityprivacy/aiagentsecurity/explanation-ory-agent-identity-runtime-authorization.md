---
title: AI Agent Identity, Delegated Authority, and Runtime Authorization
diataxis: Explanation
domain: security-privacy
topic: ai-agent-security
source: TheNewStack
source_url: https://thenewstack.io/ory-ai-agent-permissions/
date: 2026-12-22
keywords:
- knowledge-base
- ai-agent-security
- security-privacy
- explanations
---
# AI Agent Identity, Delegated Authority, and Runtime Authorization

Ory's research describes a recurring failure mode: developers give an agent a human's credentials, so logs attribute every agent action to the human. The article reports a survey of 101 technology and security decision-makers and identifies five capabilities needed to oversee agents:

1. Identify which agent is acting.
2. Trace which human user's authority it uses.
3. Understand why an action was authorized.
4. Reconstruct what the agent did.
5. Stop an action or revoke access immediately.

![Agent runtime authorization](agent-runtime-authorization.svg)

Among respondents whose agents had human-level or broader permissions, 51% said they lacked at least one of those capabilities, compared with 24% among those granting narrower permissions. The study found an association, not proof that broad permissions caused the gaps. Ory sells products in this area, so its survey should be read with that commercial interest in mind.

## Runtime denial versus a gateway block

The article quotes Ory's product lead recommending denial **inside the agent runtime**. A gateway block prevents the model from seeing the message and may cause it to try another route; runtime policy can return a denial to the model and close the loop. This makes agent identity, delegated authority, and runtime intervention architectural requirements rather than features to retrofit after production.

Other reported figures: 81% delayed or withheld at least one agent from production because of security or compliance concerns; 72% were actively implementing a defined agent security strategy; 84% called agent security a funded priority now or within 12 months.

## Control mapping for runtime authorization

OWASP's AI Agent Security Cheat Sheet recommends per-tool least privilege and enforcing authorization **outside the agent's context**. For sensitive actions, bind approval to the exact actor, tool, target, and normalized parameters; validate and consume a short-lived approval atomically immediately before execution. Also prefer just-in-time, ephemeral credentials and reauthorization when target or parameters change. These controls complement Ory's runtime-denial model rather than replacing identity and delegation auditing.

## References

- [The New Stack article](https://thenewstack.io/ory-ai-agent-permissions/)
- [Ory: AI agent axis of excessive permissions](https://www.ory.com/learn/the-ai-agent-axis-of-excessive-permissions)
- [OWASP AI Agent Security Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/AI_Agent_Security_Cheat_Sheet.html)
- [OWASP Top 10 for Agentic Applications 2026](https://genai.owasp.org/download/52117/)
