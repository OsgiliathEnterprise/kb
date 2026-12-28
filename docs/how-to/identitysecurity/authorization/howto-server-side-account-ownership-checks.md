---
title: How to Enforce Account Ownership Before Sensitive Settings Changes
diataxis: How-to Guide
domain: identity-security
topic: authorization
source: DEV.to Tech News
source_url: https://dev.to/andersonblake6857/user-account-inspection-in-logistics-saas-settings-flows-with-server-ownership-checks-36mf
date: 2026-12-28
keywords:
- knowledge-base
- authorization
- identity-security
- how-to
---
# How to Enforce Account Ownership Before Sensitive Settings Changes

In a multi-tenant settings flow, a browser-supplied `accountId`, `userId`, or device identifier is not proof of ownership. The server must load the target account and authorize the authenticated principal before allowing inspection, step-up, or mutation.

## Policy sketch

The following is a deliberately small JavaScript model of the decision logic. In a real service, `principal` comes from the authenticated session and `target` from a server-side database query, never directly from the request body:

```javascript
function authorizeInspection({ principal, target, deviceSignal }) {
  const owned =
    principal?.tenantId && principal?.userId && target &&
    target.tenantId === principal.tenantId &&
    target.ownerId === principal.userId;

  // Ownership is an authorization decision; a device fingerprint is not proof of it.
  if (!owned) return { decision: "deny", reason: "ownership" };

  // Only after ownership passes does the signal select the next verification step.
  if (!deviceSignal) return { decision: "step_up", reason: "signal_unavailable" };
  if (deviceSignal.isNew || deviceSignal.abuseSignal) {
    return { decision: "step_up", reason: deviceSignal.isNew ? "new_device" : "abuse_signal" };
  }
  return { decision: "allow" };
}
```

The decision order is important: authenticate, derive tenant/account context from the session, resolve the target server-side, and check tenant membership and ownership before serializing account data or calling an expensive fingerprint service. A step-up attempt must not bypass the ownership check. Missing targets and mismatched tenants fail closed; a missing or unusual device signal should trigger step-up for a sensitive action rather than be treated as proof that ownership changed.

## Test cases

| Principal/target relationship | Device signal | Expected result |
| --- | --- | --- |
| Same tenant and owner | No new-device or abuse signal | Allow |
| Same tenant and owner | New device or abuse signal | Step up after ownership passes |
| Different tenant or owner | Any | Deny |
| Missing target | Any | Deny with the same public response as a foreign target |
| Sensitive action, signal unavailable | Missing/unavailable | Step up or deny according to the action's risk policy |

For defense in depth, constrain the database query itself by tenant/owner (for example, Postgres RLS or an owner-scoped query), validate permissions on every request, deny by default, and use a separate authorization policy for administrative access. Client-side hiding of a settings page is not an authorization control.

To avoid an account-enumeration oracle, missing and foreign targets should produce the same caller-facing response while the internal audit event retains the reason. Log `allow`, `step_up`, and `deny` outcomes with a correlation ID, tenant ID, policy version, signal class, and decision latency; omit raw fingerprints, bearer tokens, recovery codes, and complete email addresses. Separate ownership-denial metrics from abuse-signal step-ups so a deployment regression or a fingerprint-quality change is not hidden in one combined dashboard.

[Excalidraw diagram: authentication, ownership, then step-up](howto-server-side-account-ownership-checks.svg)

## Related notes

- [Row-Level Security: authorization as a property of the data](../../../explanations/identitysecurity/authorization/explanation-postgres-rls-database-enforced-authorization.md)
- Adaptive authentication

## References

- [User Account Inspection in Logistics SaaS Settings Flows with Server Ownership Checks (DEV.to, original article)](https://dev.to/andersonblake6857/user-account-inspection-in-logistics-saas-settings-flows-with-server-ownership-checks-36mf)
- [OWASP Authorization Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authorization_Cheat_Sheet.html)
- [OWASP Authentication Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Authentication_Cheat_Sheet.html)
