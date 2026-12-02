---
name: enchanted-wilds-art-direction
description: Visual direction for The Enchanted Wilds - colourful stylised fantasy (no sci-fi), per-region moods (lighting, fog, sky), MeshStandardMaterial plus onBeforeCompile patterns, vertex-colour geometry builders, instancing/merging, and a 10-category scorecard for judging screenshots against docs/reference images. Use when changing how the game looks - lighting, fog, sky, colours, materials, scenery density, props - or when asked to review or score visuals, or to make a scene look less basic.
---

# Art direction (Enchanted Wilds)

Target: a cohesive indie look: saturated but harmonious colour, expressive silhouettes, magical light, readable combat, charming details.
References to look at before judging: `docs/reference/world_overview.png`, `enchanted_forest.png`, `crystal_valley.png`,
`sunflower_plains.png`, `forgotten_swamp.png`, `enchanted_castle.png`, `boss_encounter.png`, `combat_gameplay.png`. They are direction, not assets.
Fantasy materials only: wood, stone, iron, leather, crystals, plants, runes, lanterns, magic.

Core rule: authored forms first, then material, then lighting, then effects. Glow and fog never stand in for missing geometry.

## How the renderer is set up (`src/core/Engine.ts`, `src/world/Environment.ts`)

- sRGB output, `ACESFilmicToneMapping`, exposure 1.05 (moods override 1.05-1.12), `PCFSoftShadowMap`, one directional sun with a 140 m
  shadow frustum that follows the player (`followShadow` snaps to a 2 m grid to stop shimmer), 2048 map (4096 on high, off on low).
- Hemisphere light for sky/ground bounce; `scene.fog` linear (`Fog`); a custom sky dome (gradient, sun, clouds, stars) whose horizon is
  blended toward the fog colour so distant terrain melts into it. **No post-processing / bloom**: glow is emissive + additive sprites.
- Moods (`MOODS` table in `Environment.ts`) are blended by region proximity, so every region needs a full entry. Current identity:

| Region | Palette idea | Fog near/far | Sun | Exposure | Accent |
|---|---|---|---|---|---|
| forest | emerald canopy, warm gold shafts, mossy stone | 35/300 | warm `#ffe2a0` 2.7 | 1.06 | glowing mushrooms |
| plains | golden fields, blue sky, cream clouds | 70/400 | `#fff0c8` 3.0 | 1.08 | sunflowers, red roofs |
| valley | indigo/violet sky, stars, crystal blues and pinks | 40/330 | cool `#cfc4ff` 2.0 | 1.12 | emissive crystals |
| swamp | dark teal, thick fog, luminous plants | 14/210 | pale mint 1.6 | 1.05 | bioluminescent lime/aqua |
| castle | magenta/orange dusk, purple stone | 55/340 | `#ffc890` 2.4 | 1.10 | amber windows, lanterns |

Rule of thumb: dark regions (swamp) keep strong colour accents and value contrast; fog far >= 1.2x the longest sight line a fight needs
(boss arenas radius ~22 m must stay fully visible: never set fogNear below ~14).

## Materials

- Default is `MeshStandardMaterial` with `vertexColors`, `flatShading` for the chunky faceted look, roughness 0.85-0.96, metalness 0 for
  organic, 0.35-0.75 only for armour/metal (`src/assets/models/player.ts` `ARMOR_LOOKS`). `MeshPhysicalMaterial` only for hero glass/gems.
- Scenery materials come from `foliageMaterial(opts)` in `src/world/regions/common.ts` (cached by options): `wind`, `freq`, `tint` (instance colour
  only on tinted vertices), `glow`/`glowPulse` (per-vertex emissive), `side`, `emissive`. Reuse; do not create one-off materials per prop.
- Named roles (keep UI and world colours in step): body primary/secondary, trim (gold `#d2a546`), hazard (warning red/orange), reward
  (gold/white sparkle), magic (blue/violet/green/pink as in the VFX skill), glass/crystal, emissive signal (runes, lantern windows), ground contact (dark matte).
- Palettes for stone/wood/moss live in `src/world/props/structures.ts` (`STONE`, `STONE_DARK`, `MOSS`, `WOOD`, `WOOD_DARK`): extend those, do not invent new greys.
- Colour harmony: pick 1 dominant hue family per region, 1 complementary accent (<15 % of pixels), warm light vs cool shadow. Check hue/value in screenshots, not in code.

## Geometry and instancing (budget-friendly detail)

Detail lives in merged vertex-coloured geometry, not textures:
- `Builder` (`common.ts`) merges coloured primitives (box/cylinder/cone/sphere/blob with jitter) into one geometry; `cached(key, make)` shares it.
- `Scatter` builds chunked `InstancedMesh` per spatial cell; `StaticBatch` merges placed props per cell; `Culler` toggles chunk visibility by distance every 0.2 s.
- `sample(ctx, cx, cz, radius, spacing, fn, opts)` is the jittered-grid placer using the seeded `ctx.rand`; density multiplies by quality (0.4/0.75/1).
- Silhouette first: a prop is recognisable as a dark shape before colour. Add asymmetry and functional parts (hinges, straps, lanterns, roots).
- Primitive placeholders are not final: every visible hero/landmark prop needs authored form (see `structures.ts` for the standard: gables, thatch, banners, arches).

## Lighting recipe for a new area

1. Add the mood entry (all keys) and verify the blend at the border (walk the corridor).
2. Key = sun, one shadow caster; fill = hemisphere (sky tint over ground bounce); rim from fog/sky colour on silhouettes. No extra shadow-casting lights.
3. Local glow = emissive meshes + additive `glowPoints`/`Motes` (`common.ts`), not `PointLight` (cost grows with lit materials; none are used today).
4. Water: `createWater` in `src/world/regions/water.ts` (depth-baked foam, shallow/deep colours, optional glow); waterfalls `createWaterfall` + mist `Motes`.
5. Check low quality: shadows off, density 0.4: the scene must still read (landmarks, paths, colour).

## Scorecard (score screenshots, never title screens)

Take screenshots in active play per region (desktop 1280x720, and a 390x844 mobile frame) with `enchanted-wilds-qa-release`. Score 0-3 per
category: 0 placeholder, 1 basic styled, 2 premium stylised, 3 showcase. Premium = none below 2, average >= 2.3.

| Category | What a 2 looks like here |
|---|---|
| Art direction | each region has distinct palette, forms and mood matching its reference image |
| Hero/player | authored silhouette (cape, armour trim, weapon), readable state cues (hit flash, charge glow) |
| Enemies/bosses | role-specific silhouettes, warning-colour telegraphs, distinct from scenery |
| Rewards/interactables | chests/shrines/pickups/NPC "!" read from 15 m, glow/sparkle states |
| World/environment | foreground/mid/background layers, landmarks, paths guide the eye, dense but clear corridors |
| Materials | shared roles, vertex-colour gradients, wear, no flat grey |
| Lighting/render | intentional key/fill, fog depth, shadows grounding objects, no blown or crushed areas |
| VFX/motion | all five beats, no recoloured circles |
| UI/HUD | fantasy-themed, hierarchy, no overlap on the play path |
| Performance evidence | `renderer.info` counts reported, within budget |

Automatic fails: placeholder primitives dominating a frame; fog/darkness hiding missing geometry; HUD covering the character; no `renderer.info`
numbers after a graphics change. Details, anchors and the report format: `references/scorecard.md`.

## Verify by

- Compare each region screenshot side by side with its `docs/reference` image and list 3 concrete differences; fix the largest.
- `renderer.info.render.calls` stays within the budget in `enchanted-wilds-performance-debug` after scenery changes.
- Luminance/contrast sanity: not > 60 % of pixels one colour; boss arena fully visible; no console errors.

GLSL specifics (wind, water, terrain splat, sky): `enchanted-wilds-shaders`. Models: `enchanted-wilds-3d-assets`.
