---
name: enchanted-wilds-2d-assets
description: 2D art for The Enchanted Wilds without image files - procedural SVG item/ability/UI icons (src/ui/icons.ts), canvas-drawn textures and sprites (glow, "!" alert, map and minimap art), reference crops for img2threejs - plus an optional add-on for generating reference images with fal.ai or pollinations (originality, no copying reference art, licensing, provenance). Use when adding an icon for a new item or ability, making a sprite or texture, drawing map art, preparing a reference image for a 3D asset, or deciding whether to generate an image at all.
---

# 2D assets (Enchanted Wilds)

Default: **no image files in the runtime.** Icons are procedural SVG strings, textures are drawn on a `<canvas>` once and cached, terrain/map art is rendered from game data. This keeps the bundle small,
the style consistent (everything shares palette tokens) and the licensing trivial.

## Procedural item and ability icons (`src/ui/icons.ts`)

| API | Use |
|---|---|
| `itemIconSvg(key, color)` | 48x48 viewBox SVG for an `ItemDef.icon` key (`sword`, `axe`, `armor`, `charm`, `ring`, `amulet`, `potion`, `heart`, `flower`, `mushroom`, `ore`, `crystal`, `pelt`, `moss`, `lantern`, `sigil`...), gradients derived from `color` via `shade(hex, amt)` |
| `itemIcon(def \| id, extraCls)` | framed "gem" span with category tint (`weapon`, `armor`, `trinket`, `consumable`, `material`, `quest`) |
| `abilityIconSvg(key, color)` | `bolt`, `whirl`, `nova`, `bloom` + default orb |
| `icon(name, cls)` / `UI_ICONS` | small HUD/menu glyphs |

Add an icon (checklist):
1. New `ItemDef.icon` key in `src/items/ItemDB.ts` (or reuse an existing key with a new colour: preferred).
2. Add a `case` in `itemIconSvg`: viewBox 0 0 48 48, 2-4 shapes, fill with the generated gradients (`F` = body, `G` = gold, `W` = wood), stroke with `lo`, thickness 1-2, one highlight. Read at 32 px and 64 px.
3. Silhouette must differ from siblings in its category (a potion vs a heart crystal vs a mana bloom must not be the same blob), and not rely on colour alone.
4. Results are cached by `key + color`; gradient ids use a module counter `uid` so several icons on one page never collide. Do not hand-write `id="a"`.
5. Check in the UI harness (`src/ui/dev/harness.html`) in the inventory grid and the shop at 1x and 2x DPR.

Style rules: chunky rounded shapes, gold trim, soft top-left light, dark navy/brown outline, no text inside icons, no thin hairlines (< 1 unit), no sci-fi shapes. Ability icons use their `ABILITIES[...].color`.

## Canvas textures and sprites

Existing patterns to copy: enemy alert "!" and health bars (`Enemy.ts`: one 64 px canvas -> `CanvasTexture`, `SpriteMaterial` shared, `depthTest:false`), soft glow sprite for pickups (`src/assets/models/pickup.ts`
`glowTex`), terrain shaded relief for minimap/map (`src/ui/mapart.ts` `terrainCanvas(physics, 'mini' | 'parchment')`, cached per style).

Rules:
- Create once at module/first use, share the texture and material, never per instance. Set `texture.colorSpace = THREE.SRGBColorSpace` for colour maps (data maps stay linear).
- Power-of-two sizes <= 256 px for sprites, <= 1024 for baked maps; `generateMipmaps` off + `LinearFilter` for sprite/UI textures that never minify.
- Anything drawn by `getImageData/putImageData` over the whole world (map) is built lazily and cached; do it behind the loading screen, not mid-combat.
- Dispose with the owner (`texture.dispose()`); module-level shared textures live for the session.
- Text on canvas: draw with a stroke for legibility (`strokeText` then `fillText`), fonts from the page (Cinzel/Nunito are loaded in `index.html`); wait for `document.fonts.ready` for important plates.
- Seamless tiles: draw 3x3 in a test canvas and look for seams before using as a repeat texture; terrain detail is in the shader instead (see shaders skill).

## Reference crops for 3D assets

`scripts/assets/make_references.py` (stdlib only) crops `docs/reference/inventory_ui.png` into `assets-src/hero/reference.png` and `assets-src/sword/reference.png`, and rasterises labelled concept sketches for the
villager and chest because the reference set contains none. Rules: keep the original untouched; the crop is only for analysis (reconstruct by code, do not trace pixels into shipped textures);
sketches are labelled as sketches; add the new asset's crop box to the script so it is reproducible; record the source file and crop box in the spec's `viewEvidence`.

## Optional add-on: generating reference or concept images (fal.ai, pollinations)

Only when the user wants new concept art as input for img2threejs or for mood boards. The cloud sessions where the game is built have a proxy that injects credentials for `api.fal.ai` and `gen.pollinations.ai`:
no API keys in code, files, commands or chat; never in `src/`. Generated images are **inputs for analysis**, never shipped textures, UI art or icons.

Guardrails:
1. **Originality**: prompt for original fantasy designs ("stylised fantasy village healer, original character, no existing franchise"); never name artists, studios, games or characters; do not feed `docs/reference/*.png`
   back as an image-to-image source to "recreate" it; do not paste its content into prompts.
2. **No copying**: the repo's reference images are direction. A generated lookalike of a reference is still a derivative: vary silhouette, palette and props.
3. **Licensing/provenance**: record in `assets-src/<id>/provenance.md` the service, model, prompt, seed, date, URL of the terms; check that the service terms allow commercial use of outputs; if unknown, treat the image as analysis-only and
   do not distribute it (keep it out of the repo or in a gitignored folder).
4. **Spec-friendly prompts**: single subject, centred, full body, neutral background, front view (plus a 3/4 or back view as separate images), flat even light, no text, no watermark, no cropping: img2threejs needs unobstructed views and will refuse unsuitable references.
5. **Cost and retries**: one candidate set (<= 4 images) per asset, pick one, do not loop; log failures. Download immediately (temporary URLs).
6. **Review before use**: reject images with fake text, extra limbs, real logos/faces, modern/sci-fi elements. Then run the 3D workflow from `enchanted-wilds-3d-assets`.
7. Fallback when the services are unreachable: author a clear labelled sketch with `make_references.py` style code and say it is a sketch.

## Verify by

- Icons render in inventory/shop/quest log (screenshot), unique per item, recognisable at 32 px, and `document.querySelectorAll('svg [id]')` has no duplicate ids.
- Textures: `renderer.info.memory.textures` does not grow with spawns; no console warnings about non-power-of-two mipmaps.
- Any generated image has a provenance entry; `git status` shows no binary files you did not intend to add; no keys or temp URLs in committed files.
