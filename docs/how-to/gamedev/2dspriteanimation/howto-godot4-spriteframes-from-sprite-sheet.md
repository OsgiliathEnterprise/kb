---
title: Building Godot 4 SpriteFrames (.tres) from a Sprite Sheet
diataxis: How-to Guide
domain: gamedev
topic: 2d-sprite-animation
source: DEV.to Tech News
source_url: https://dev.to/atelier10e/how-to-make-a-godot-4-spriteframes-tres-from-a-sprite-sheet-aa8
date: 2026-12-02
keywords:
- knowledge-base
- 2d-sprite-animation
- gamedev
- how-to
---
# Building Godot 4 SpriteFrames (.tres) from a Sprite Sheet

Turn a grid sprite sheet (one row per animation, fixed cell size) into a Godot 4 `SpriteFrames` resource — by hand in the editor for one or two animations, or with a ~40-line Python script when you have many rows and colour variants. A SpriteFrames resource saved as `.tres` is plain text, which is what makes generation possible.

## Before you start: two settings that save an hour

- **Nearest filtering for pixel art:** Project Settings › Rendering › Textures › Canvas Textures › Default Texture Filter = `Nearest`. Otherwise 16×16 sprites look blurry (Godot filters textures linearly by default). You can also set the node's Texture › Filter to Nearest per node.
- **One row per animation, fixed cell size.** Both methods assume a grid: every frame is the same width and height, each row holds one animation (idle, walk, hurt…). Empty cells at the end of a short row are fine.

## Method 1 — the editor dialog (one or two animations)

1. Add an `AnimatedSprite2D` node. In the Inspector, click *Sprite Frames › New SpriteFrames*, then click the new resource: the **SpriteFrames panel** opens at the bottom.
2. Rename the `default` animation (double-click it), e.g. `idle`. Use *Add Animation* for the others.
3. With an animation selected, click the grid icon **Add frames from a Sprite Sheet** and pick your PNG.
4. Set **Horizontal** = frames per row (the widest row) and **Vertical** = number of rows. Check the grid lines match the sprites; use Separation/Offset if your sheet has padding (some packs use a 1–2 px gap).
5. Click the frames of *one row*, in order, then *Add N frame(s)*.
6. Set the animation **speed (FPS)** and toggle **Loop** off for one-shot animations (hurt, death, attack).
7. Repeat per row, tick *Autoplay on Load* for `idle`, and save the SpriteFrames as a `.tres` (right-click the property › Save) so other enemies can reuse it.

This is fine for one character. It gets tedious with 4 animations × 8 colours = 32 slicing passes, and it is easy to click a frame out of order.

## The .tres format (what the script writes)

A Godot 4 SpriteFrames resource (`format=3`) has three parts: one `ext_resource` pointing at the sheet, one `AtlasTexture` sub_resource per frame with its `Rect2` region, and a `[resource]` block listing the animations (frames, loop flag, name, speed):

```
[gd_resource type="SpriteFrames" load_steps=19 format=3]

[ext_resource type="Texture2D" path="res://slimes/green/green_all.png" id="1_sheet"]

[sub_resource type="AtlasTexture" id="AtlasTexture_idle_0"]
atlas = ExtResource("1_sheet")
region = Rect2(0, 0, 16, 16)

...

[resource]
animations = [{
"frames": [{
"duration": 1.0,
"texture": SubResource("AtlasTexture_idle_0")
}, ...],
"loop": true,
"name": &"idle",
"speed": 6.0
}, ...]
```

## Method 2 — generate the .tres with a script (many variants)

Save this as `sheet_to_spriteframes.py` (MIT licence per the source):

```python
#!/usr/bin/env python3
"""sheet_to_spriteframes.py - turn a sprite sheet into a Godot 4 SpriteFrames .tres

Each row of the sheet is one animation. Example:
  python3 sheet_to_spriteframes.py slime_all.png res://art/slime_all.png 16 16 \
      idle:4:6:loop hop:6:10:loop hurt:2:8 death:5:10 > slime_spriteframes.tres
Arguments: sheet file (checked for existence), its res:// path,
frame width, frame height, then one name:frames:fps[:loop] per row, top to bottom.
"""
import os
import sys

def main(argv):
    if len(argv) < 6:
        sys.exit(__doc__)
    sheet, res_path, fw, fh = argv[1], argv[2], int(argv[3]), int(argv[4])
    if not os.path.exists(sheet):
        sys.exit(f"sheet not found: {sheet}")
    subs, anims = [], []
    for row, spec in enumerate(argv[5:]):
        parts = spec.split(":")
        name, count, fps = parts[0], int(parts[1]), float(parts[2])
        loop = len(parts) > 3 and parts[3] == "loop"
        ids = []
        for i in range(count):
            sid = f"AtlasTexture_{name}_{i}"
            subs.append(f'[sub_resource type="AtlasTexture" id="{sid}"]\n'
                        f'atlas = ExtResource("1_sheet")\n'
                        f'region = Rect2({i * fw}, {row * fh}, {fw}, {fh})\n')
            ids.append(sid)
        frames = ", ".join('{\n"duration": 1.0,\n"texture": SubResource("%s")\n}' % s for s in ids)
        anims.append('{\n"frames": [%s],\n"loop": %s,\n"name": &"%s",\n"speed": %s\n}'
                     % (frames, "true" if loop else "false", name, repr(fps)))
    out = [f'[gd_resource type="SpriteFrames" load_steps={len(subs) + 2} format=3]\n',
           f'[ext_resource type="Texture2D" path="{res_path}" id="1_sheet"]\n']
    out += subs
    out.append("[resource]\nanimations = [%s]\n" % ", ".join(anims))
    sys.stdout.write("\n".join(out))

if __name__ == "__main__":
    main(sys.argv)
```

Usage — arguments are the sheet on disk, its `res://` path inside the project, frame width and height, then one `name:frames:fps[:loop]` per row from top to bottom:

```sh
python3 sheet_to_spriteframes.py slime_all.png res://art/slime_all.png 16 16 \
    idle:4:6:loop hop:6:10:loop hurt:2:8 death:5:10 > slime_spriteframes.tres
```

Drop the resulting file into your project and assign it to the `AnimatedSprite2D`'s *Sprite Frames*. Notes:

- The output follows the text format Godot 4 itself writes (`format=3`, no `uid` — Godot adds one when it re-saves the file).
- The `res://` path must match where the PNG really is; if you move it, Godot's *Fix Dependencies* dialog repairs the link.
- To loop through colour variants, call the script once per sheet in a shell loop.

## Common problems

- **Sprite "jitters" between animations:** frames of different rows are not aligned on the same feet line. Keep the character's feet on the same pixel row in every cell and set the node's `offset` once (e.g. `Vector2(0, -8)` for 16×16 so the node origin sits at the feet).
- **Death plays forever:** loop is still on. Turn it off and connect `animation_finished` to `queue_free()`.
- **Frames bleed from the next cell:** the sheet has padding; account for it in Separation (editor) or in the `Rect2` maths (script).
- **Everything is blurry:** Nearest filtering, see above.

## SpriteFrames vs AnimationPlayer

SpriteFrames with `AnimatedSprite2D` is the simplest way to flip through frames at a fixed speed. Use `AnimationPlayer` with a `Sprite2D`'s frame property instead when you also animate other properties (hitboxes, sounds, position) on the same timeline.

## References

- [How to make a Godot 4 SpriteFrames (.tres) from a sprite sheet (DEV.to)](https://dev.to/atelier10e/how-to-make-a-godot-4-spriteframes-tres-from-a-sprite-sheet-aa8)
