---
title: Re-anchoring Comments When Untrusted HTML Changes
diataxis: Explanation
domain: backend-engineering
topic: app-server-architecture
source: DEV.to Tech News
source_url: https://dev.to/igorkasyanchuk/pinning-comments-to-html-that-keeps-changing-notes-from-a-rails-8-app-23be
date: '2026-12-29'
keywords:
- knowledge-base
- app-server-architecture
- backend-engineering
- explanations
---
# Re-anchoring Comments When Untrusted HTML Changes

Artifacto lets reviewers comment on generated HTML reports that agents later replace at the same URL. A CSS selector alone is insufficient: inserting one paragraph can make a valid selector point to a different paragraph. The article's design combines browser isolation, fractional coordinates, and text-based re-anchoring.

![Untrusted HTML comment anchoring flow](explanation-artifacto-html-comment-reanchoring.svg)

## Isolate the uploaded document

The Rails app serves untrusted HTML in an iframe with a restrictive Content Security Policy. The controller inherits from `ActionController::Base`, not `ApplicationController`, to avoid session, cookie, and shared-callback leakage. `allow-same-origin` is only included when a separate content host is configured; otherwise the sandbox receives an opaque origin and cannot read application storage or `localStorage`.

The policy also limits script, style, image, connection, form, and frame sources. The article acknowledges that CSP cannot prevent every navigation or URL-based data leak, so the iframe sandbox and deployment topology remain part of the boundary.

## Capture an anchor with `postMessage`

Injected browser code sends the parent app a selector, a short text quote, and fractional click coordinates:

```javascript
var rect = el.getBoundingClientRect();
send({
  type: "artifacto:anchor",
  selector: cssPath(el),
  quote: (el.textContent || "").trim().slice(0, 200),
  fx: rect.width ? (event.clientX - rect.left) / rect.width : 0,
  fy: rect.height ? (event.clientY - rect.top) / rect.height : 0,
  x: event.clientX,
  y: event.clientY
});
```

`fx` and `fy` are fractions rather than pixels, so they tolerate different window widths. Rails clamps untrusted values to `[0.0, 1.0]`:

```ruby
def self.fraction(value)
  return nil if value.blank?
  Float(value, exception: false)&.clamp(0.0, 1.0)
end
```

Storing only the top-left pixel would misplace clicks in empty areas; fractional coordinates preserve more of the original position.

## Re-anchor by quote after an update

On reload, first try the saved selector and verify that the element still contains the quoted text. If it does not, search for the deepest element containing that quote. The article warns that `querySelectorAll("*")` returns parents before children, so the last matching element is the deepest one.

The text search skips `script`, `style`, `noscript`, `template`, and `title`; otherwise JavaScript source can produce a match with no visible box. The UI distinguishes same-place anchors, moved text anchors, missing text, and completely missing elements with blue, violet, and red states.

Agents retrieve comments through an API and are instructed to find the location by quote rather than trust the old selector:

```bash
curl -sS https://artifacto.igorkasyanchuk.com/api/v1/artifacts/$SLUG/comments
```

## References

- [DEV.to architecture notes and code](https://dev.to/igorkasyanchuk/pinning-comments-to-html-that-keeps-changing-notes-from-a-rails-8-app-23be)
- [Artifacto source repository](https://github.com/igorkasyanchuk/artifacto)
