---
title: Why Excalidraw JSON Bindings Matter More Than Arrow Coordinates
diataxis: Explanation
domain: programming
topic: frontend-javascript
source: DEV.to Tech News
source_url: https://dev.to/bbt-es/que-lee-claude-realmente-cuando-le-das-una-pizarra-de-osfoundry-1g1l
date: 2026-12-28
keywords:
- knowledge-base
- frontend-javascript
- programming
- explanations
---
# Why Excalidraw JSON Bindings Matter More Than Arrow Coordinates

An `.excalidraw` file is JSON with an `elements` array. A drawing tool can read that array without understanding the visual scene, but coordinates alone do not express all of the relationships in the scene.

## Bound arrows versus nearby arrows

A text element stores its readable content in `text.content`. An arrow stores its geometry in `points` and can also store `startBinding` and `endBinding`. A binding identifies an element with `elementId` and includes focus/gap information. If those bindings are absent, the arrow is still drawable, but it is not semantically attached to a particular node; moving that node will not move the arrow through the binding mechanism.

```json
{
  "id": "arrow-1",
  "type": "arrow",
  "points": [[0, 0], [120, 40]],
  "startBinding": { "elementId": "note-1", "focus": 0, "gap": 1 },
  "endBinding": null
}
```

This distinction matters when an LLM is asked to “read a whiteboard.” Bounding-box proximity can guess that an arrow belongs to a nearby label, but it can select the wrong node when boxes overlap or when several arrows share an endpoint. Explicit bindings are stronger evidence than visual proximity.

## A small inspection example

```python
import json

with open("board.excalidraw", encoding="utf-8") as handle:
    board = json.load(handle)

for element in board.get("elements", []):
    if element.get("type") == "arrow":
        print(
            element.get("id"),
            element.get("startBinding"),
            element.get("endBinding"),
        )
```

The source article's Python approach similarly reads the `elements` list and uses the standard library. Its limitations are also useful: frames, groups, and locked elements need explicit handling, and a proximity heuristic is not a complete semantic reader.

## Practical rule

When extracting diagram content, preserve element IDs and bindings first; use geometry only as a fallback. Do not treat a missing binding as proof that two elements are unrelated, and do not silently discard locked or grouped elements without recording that limitation.

[Excalidraw diagram: bound and unbound arrows](explanation-excalidraw-json-bindings.svg)

## References

- [Qué lee Claude realmente cuando le das una pizarra de osFoundry (DEV.to, original article; Spanish)](https://dev.to/bbt-es/que-lee-claude-realmente-cuando-le-das-una-pizarra-de-osfoundry-1g1l)
- [Excalidraw SDK JSON schema](https://plus.excalidraw.com/docs/sdk/codebase/json-schema)
