---
title: 'Azure Key Vault Certificate Auto-Renewal: How Long Until Consumers Serve the
  New Version'
diataxis: Explanation
domain: cloud-infrastructure
topic: azure
source: DEV.to Tech News
source_url: https://dev.to/xdsai/azure-key-vault-auto-renewal-how-long-until-app-gateway-app-service-and-front-door-serve-the-new-5a9n
date: 2026-12-02
keywords:
- knowledge-base
- azure
- cloud-infrastructure
- explanations
---
# Azure Key Vault Certificate Auto-Renewal: How Long Until Consumers Serve the New Version

Key Vault makes renewal look finished: the lifetime action is set, the issuer is configured, "Automatically renew at a given percentage lifetime" is selected. Then a listener serves an expired certificate anyway, and the vault shows a new version issued weeks earlier. The root cause: **Azure Key Vault certificate auto-renewal is a pull model**. The vault creates versions; Application Gateway, App Service, and Front Door each decide when to go looking for a new one — and some never look at all.

## What "renewed" means inside Key Vault

A Key Vault certificate is a versioned object. When the AutoRenew lifetime action fires, Key Vault creates a **new version with a new identifier and a new secret holding the PFX**. The previous version stays enabled until its own notAfter date. No webhook, no config push — the only thing that changes is where the versionless URI points.

Whether renewal completes without a human depends on the issuer:

- **Integrated issuers (DigiCert, GlobalSign)**: Key Vault places the order with your CA account credentials and merges the result itself. These partners only issue OV/EV through Key Vault, so orders can still stall at the CA (lapsed organization validation, redo domain validation, rotated account credential). Under the CA/B Forum **SC-081v3** schedule, DCV reuse dropped to 200 days in March 2026, falls to 100 days in March 2027 and 10 days in March 2029 — by that last phase nearly every renewal needs fresh DCV, and an integrated order waiting on DCV just sits as a pending certificate operation nobody checks.
- **Non-integrated CAs**: Key Vault generates the key and CSR, then waits. Someone must download the CSR, submit it to the CA, and merge the signed certificate back. Autorotation does not apply; the most your lifetime action can do is email the vault's contacts.
- **Self-signed**: auto-renews fine, but irrelevant for public-facing endpoints.

## The shrinking renewal margin

New portal certificates default to 12 months validity with auto-renewal at 80% of lifetime. Apply that 80% trigger to the CA/B Forum maximum-lifetime caps and the margin disappears:

| Max lifetime | In effect from | Renewal fires at | Days left when it fires |
| --- | --- | --- | --- |
| 398 days | before March 2026 | ~day 318 | ~80 |
| 200 days | March 15, 2026 | day 160 | 40 |
| 100 days | March 15, 2027 | day 80 | 20 |
| 47 days | March 15, 2029 | ~day 38 | ~9 |

Eighty days covered downstream sloppiness; nine won't. Worse, Key Vault policy validity is in **whole months** that don't line up with the caps: under the 200-day cap the longest you can request is 6 months (181–184 days); under 47 days only 1 month fits (28–31 days) — about two-thirds of the allowed lifetime, so you renew ~50% more often than necessary, and 80% of a 30-day certificate leaves six days of margin. Check `notAfter` on your most recent version instead of trusting the policy.

## How each consumer picks up the new version

### Application Gateway
The best-documented rotation: v2 instances **poll Key Vault every 4 hours** and rotate the listener certificate if a newer version exists — but only if the listener references a **versionless secret identifier** (URI stops at the secret name). Any gateway change, even a tag edit, forces an immediate check. A versioned identifier pins the gateway to that exact version until it expires, however many renewals happen in between.

The gateway authenticates with a single user-assigned managed identity needing Get on secrets (or Key Vault Secrets User). If it can't reach the vault or find the object, **the listener goes into a disabled state** — one broken permission kills the listener outright. Visible only via Resource Health and the Advisor recommendation "Resolve Azure Key Vault issue for your Application Gateway", if anyone has alerts on them.

### App Service
App Service imports by vault + secret name, so it always tracks the latest version; renewed versions **sync automatically within 24 hours** (or hit Sync under Bring your own certificates). Two traps:

1. **Identity**: App Service does not fetch with your app's managed identity. It uses the App Service resource provider's service principal (public cloud app ID `abfa0a7c-a6b6-4736-8310-5855508787cd`), which needs Key Vault Certificate User or Get on secrets/certificates. No team owns it, so access reviews remove it — and Bicep/ARM role assignments usually need that principal's *object ID* in your tenant, not the app ID, so copied templates fail confusingly.
2. **Uploaded PFX = pinning**: a certificate exported from Key Vault and uploaded as a file sits in the same list as real imports but never gets an automatic binding update. It just expires.

### Front Door
Standard/Premium reference Key Vault through a secret resource with a version choice: **Latest** (new version can take **up to 72 hours** to deploy) or a specific version (reselect by hand after every renewal, forever). You can't flip an existing secret between modes — add a new certificate and repoint the domain. Front Door is also the fussiest:

- Vault must be in the **same subscription** as the Front Door profile
- With network restrictions, the **trusted Microsoft services bypass** must be on
- Access via managed identity or the `Microsoft.AzureFrontDoor-Cdn` service principal with Get on secrets/certificates (app registration method is being deprecated)
- **No elliptic curve certificates**: if someone "modernizes" the issuance policy to EC, Key Vault renews successfully and hands you a certificate Front Door can't use

## The quiet failure modes

Everything below fails silently right up until expiry:

1. **Lost access via RBAC migration** (the big one): migrating a vault from access policies to Azure RBAC stops access policies applying the moment the permission model changes. Unless role assignments already exist for the gateway identities, the App Service resource provider principal, and Front Door's principal, they all lose access at once. Nothing breaks that day — App Service and Front Door keep serving what they have until it expires; Application Gateway disables the listener as soon as it notices.
2. **Network rules**: switching a vault to selected networks cuts off any consumer without a working path (for the gateway: Microsoft.KeyVault service endpoint on the gateway subnet plus trusted-services bypass, or a private endpoint with `privatelink.vaultcore.azure.net` linked to the gateway's VNet). Custom DNS returning the public address instead of the private one fails exactly like an access denial.
3. **Disabled versions**: a versionless reference does *not* fall back to the previous version — it resolves to the disabled one and gets "Operation get is not allowed on a disabled secret".
4. **Soft delete**: every reference returns not-found, and you can't create a replacement under the same name until someone recovers or purges the old one.
5. **IaC undoing the fix**: Terraform's `azurerm_key_vault_certificate` exports both versioned `secret_id` and `versionless_secret_id`; Bicep has the same split (`secretUriWithVersion` vs `secretUri`), and Front Door secrets have an explicit use-latest flag. Plenty of modules wire the versioned one in, so a 2am portal fix is written back by the next pipeline run. Slower variant: someone adds `ignore_changes` to silence the post-renewal diff — now the gateway is pinned for good.

## The real timeline

Four stages sit between Key Vault deciding to renew and every client seeing the new certificate:

1. **Trigger** — whenever your lifetime action says it should
2. **Issuance** — minutes if validation is current, days if not (and "not" gets more common as DCV reuse shrinks); with a non-integrated CA, as long as the human takes
3. **Pickup** — up to 4h (App Gateway), 24h (App Service), 72h (Front Door). Gateway instances poll independently, so different instances can serve different certificates for a while
4. **Drain** — existing connections keep the certificate they negotiated; matters for long-lived connections and for monitors that reuse a connection

A failure makes you sit through the pickup window **twice**: once to find out nothing changed, again after the fix. A permission problem on a vault behind Front Door costs six days of waiting before you count diagnosis time.

## Detection that doesn't trust the platform

The vault thinks it succeeded; what matters is what the endpoint serves. Build detection in layers, cheapest first:

1. **Event Grid**: subscribe to `Microsoft.KeyVault.CertificateNewVersionCreated` and treat each event as the start of a timer — within the slowest consumer's window, every endpoint using that certificate should serve the new serial. Also subscribe to `VaultAccessPolicyChanged` (fires on permission-model switches, the change behind most mass lockouts). `CertificateNearExpiry` is less useful than it looks: it always fires 30 days before expiry — with 100-day certificates that's ten days before every normal renewal, and with 47-day certificates it fires 17 days *after* issuance. The signal worth having is the event that **never arrives**: no new-version event by the date your lifetime action should have fired means the renewal is stuck at the CA.
2. **Reference inventory** (Resource Graph or ARM API): list every Application Gateway SSL certificate with a Key Vault secret ID, every `Microsoft.Web/certificates` resource, and every Front Door secret. Flag gateway IDs ending in a version segment, Front Door secrets not set to Latest, and App Service certificates with no Key Vault source. App Service certificate resources carry a status field reporting values like `AzureServiceUnauthorizedToAccessKeyVault` — alert on it directly.
3. **Endpoint probing** (the only layer that tells you what users get): for each public hostname, connect with the correct SNI, read the leaf certificate's serial and thumbprint, compare to the vault's current version. A mismatch inside the pickup window is normal; a mismatch after the window is your alert, and the time left on the old certificate tells you how urgent it is. Hit each gateway more than once (different instances) and probe Front Door from several regions.

## Remediation checklist

- Pull every Key Vault reference across subscriptions; fix versioned ones. **Start with the IaC**, or the next pipeline run undoes your portal fixes
- Before anyone touches a vault's permission model, confirm role assignments exist for gateway identities, the App Service resource provider principal, and Front Door's principal
- Move lifetime actions from percentage to **days-before-expiry**, sized around your slowest consumer: 2x the slowest pickup window + worst realistic issuance delay + a weekend + team reaction time. For Front Door on one-month certificates that puts renewal around the halfway point — check how your DigiCert/GlobalSign contract counts issuances before changing policy vault-wide
- Route Event Grid and Application Gateway Resource Health alerts to something that pages a person
- Probe what endpoints actually serve and compare against the vault

## References

- [Azure Key Vault auto-renewal: how long until App Gateway, App Service, and Front Door serve the new certificate — DEV Community](https://dev.to/xdsai/azure-key-vault-auto-renewal-how-long-until-app-gateway-app-service-and-front-door-serve-the-new-5a9n)
- Diagram: `key-vault-renewal-propagation.excalidraw` (same folder)
