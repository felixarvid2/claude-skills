# Visual scorecard and review procedure

Use for any "make it look better", "review the visuals" or release check. Score what the player sees in active play.

## Procedure

1. Build and serve a production preview (`enchanted-wilds-qa-release`). Use Playwright + SwiftShader.
2. Teleport and capture, per region, 3 views each: hub/landmark, a combat spot, a path/transition. Use `__game.player.teleport(x, z, yaw)`;
   wait ~1.5 s (SwiftShader runs 1-20 fps) so the camera and culler settle; hide the HUD for scenery shots (`#ui-root{visibility:hidden}`),
   keep it for UI/combat shots.
3. View each PNG. For every region list: (a) what matches the reference image, (b) three concrete deltas, (c) any automatic failure.
4. Score the ten categories 0-3; compute the average; list the single next change per category scoring < 2.
5. Record `renderer.info.render.calls/triangles` and `memory.geometries/textures` for the worst view.

## Calibration

| Score | Looks like |
|---|---|
| 1 | flat colours, empty ground, primitive props, glow/fog doing the work, generic HUD |
| 2 | authored props in layers, intentional lighting, region mood, readable telegraphs, themed HUD |
| 3 | dense authored world that also aids readability, distinctive silhouettes everywhere, polished transitions |

If a frame reads closer to a 1 than to the reference image it is a 1-2 regardless of how much code produced it.

## Measured signals (advisory, compute from the PNG)

- dominant colour share > 0.6 or colour entropy < 3 bits: sparse flat scene (evidence against World/Materials above 2)
- edge density < 0.04: empty or primitive-dominated framing
- luminance contrast (p95 - p5) < 60/255: fog or darkness compression (evidence against Lighting above 2)

A small Playwright `page.screenshot` -> canvas `getImageData` snippet can compute these in-page; do not add noise to raise them.

## Region checklist (what must be visible)

| Region | Must see |
|---|---|
| Forest | giant trees with canopy, winding path, stream, glowing mushrooms, old stone, clearings, wildlife motes |
| Valley | blue/violet/pink crystals, waterfall + mist, ruins, rune pillars lit/unlit states |
| Plains | golden fields with sway, windmill, village roofs, fences, watchtower, hay/barn |
| Swamp | twisted trees, boardwalks, luminous plants, deep water with glow, ruins, thick fog with colour accents |
| Castle | plateau courtyard, towers with amber windows, banners, hedges/topiary, statues, throne hall |

## Report format

```
Region: forest   Before/after: n/a
Art 2 | Hero 2 | Enemies 2 | Interact 1 | World 2 | Materials 2 | Light 2 | VFX 2 | UI 2 | Perf 2   avg 1.9
Evidence: <one line per category>
Automatic failures: none
Diagnostics: calls 212, tris 410k, geoms 180, textures 14 (medium, 1280x720, SwiftShader)
Next: chests need a glow state; add rim light colour to the shrine
```
