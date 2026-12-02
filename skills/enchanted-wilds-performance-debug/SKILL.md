---
name: enchanted-wilds-performance-debug
description: Performance budgets and debugging for The Enchanted Wilds - reading renderer.info, draw-call/triangle/geometry/texture budgets, instancing and merging, disposal rules, per-frame allocation hot spots, quality tiers (low/medium/high), black-screen, NaN and shader-compile triage, and what SwiftShader headless numbers do and do not mean. Use when fps drops or hitches, memory grows, the canvas is black or flickers, a mesh vanishes or is pink, the console shows WebGL errors, or before declaring a graphics-heavy change done.
---

# Performance and debugging (Enchanted Wilds)

Measure first, change one thing, measure again. Profile the **production preview** (`vite build` + `vite preview`), not the dev server, on a fixed scenario.

## Instrumentation already there

- `__game.engine.renderer.info` -> `render.calls/triangles/points/lines`, `memory.geometries/textures`, `programs.length`.
- `__game.fps` (0.5 s average, shown by the `showFps` setting in the HUD), `__game.mode`.
- Quality tiers (`src/core/Settings.ts`, applied in `Engine.applyQuality`): low = DPR <= 1, shadows off, far 600, 4 m terrain step, scenery density 0.4; medium = DPR <= 1.5, shadows 2048, density 0.75 (default); high = DPR <= 2, shadows 4096, density 1.
  Changing quality at runtime re-applies renderer settings; terrain/scenery density only change on rebuild (reload).

Capture in Playwright:
```ts
const info = await page.evaluate(() => { const r = (window as any).__game.engine.renderer.info; return { calls: r.render.calls, tris: r.render.triangles, geoms: r.memory.geometries, tex: r.memory.textures, progs: r.programs.length }; });
```
Take it at: spawn (forest start), Willowmere hub (most props + NPCs), a combat with 4+ enemies, a boss fight with summons, castle courtyard (tallest/most complex). Report the worst.

## Budgets (starting contracts: record measured values here and tighten)

| Metric (worst active view, medium) | Desktop | Mobile / low |
|---|---|---|
| Draw calls `info.render.calls` | <= 300 | <= 150 |
| Triangles `info.render.triangles` | <= 750k | <= 300k |
| Geometries / textures | <= 300 / <= 60 | <= 200 / <= 40 |
| Shadow-casting lights | 1 (the sun) | 0 (low) |
| Programs `info.programs.length` | stable after warm-up | stable |
| Frame time target | 16.6 ms on a mid laptop | 33 ms |
| Live particles | <= 3000 (hard cap in `Vfx`) | same |

Where the cost goes in this project: terrain (12x12 chunks, 2 m step), chunked `Scatter` instanced scenery with `Culler`, merged `StaticBatch` props, additive particles/rings (overdraw), shadow pass over
everything that casts, DOM HUD updates, enemy rigs (each enemy = a group of meshes; 100+ awake enemies would matter, current `SPAWNS` total ~63 enemies, asleep beyond 120 m).

## Optimisation order (payoff first)

1. Instancing / merging for repeats (`Scatter`, `StaticBatch`, `Builder`); share geometry and materials (`cached`, `foliageMaterial` cache, module-level caches in model factories).
2. Distance culling (`Culler`, `EnemyManager` sleep 120 m / hide 180 m, `World.update` skips interactables > 120 m), LOD only where silhouettes are large.
3. Cheaper shadows: fewer casters (`cast:false` on small scatter), smaller map, `followShadow` frustum 140 m wide; contact blobs for small props.
4. DPR cap / quality tier; avoid transparent full-screen layers; keep additive particles small.
5. No per-frame allocations (below), pools for effects/projectiles (`Vfx`, `Combat`, `Hazards` are pooled).
6. Bundle: three is its own chunk (`manualChunks`); do not import `three/examples/jsm` modules you do not use.

### Per-frame allocation hot spots (known; fix when touching the file)

`CameraRig.update` allocates a `new Vector3` for the look target every frame; `Vfx.slashArc/sparkle/levelUp/heal/cloud` allocate a `Vector3` per call; `Player.dealDamage`/`Enemy.takeDamage` clone positions per hit
(acceptable: event-rate, not frame-rate); `Enemy.update` and `Combat.update` must stay on module scratch vectors. Detect: heap sawtooth in `performance.memory.usedJSHeapSize` over 60 s of idle camera movement.

### Disposal rules

- Geometry/material/texture sharing is intentional: **never** call `disposeObject(root)` (`src/core/Engine.ts`) on a model built from cached/shared geometry or materials; dispose only what the owner created uniquely
  (boss arena meshes, per-instance materials, canvas textures). Enemy/boss `dispose()` removes from the scene and unregisters from `Combat` but leaves shared caches alone.
- `resetAll()` rebuilds enemies: check `info.memory.geometries` is flat across 10 deaths/respawns.
- Remove listeners and bus subscriptions with the owner (the `bus.on` return value is the unsubscribe function); long-lived singletons (UI, audio) subscribe once.

## Debug triage (ordered)

1. Reproduce with the exact URL/build; capture console (`page.on('console'|'pageerror')`), failed requests, and `#boot-error` text (`main.ts` prints the startup error there).
2. **Black/blank canvas**: canvas size > 0 and DPR sane; exactly one animation loop (`renderer.setAnimationLoop` is set once in `Game.init`); mode is not `loading` (check `__game.mode`); camera inside geometry or `far` too small;
   `scene.background`/sky dome present (sky uses `depthTest:false`, `renderOrder -100`); fog far/near sane; NaN position (below); region builder threw (`[regions] <name> failed` in console: the world still starts but is empty);
   resize happened after drawing (see `threejs-web-game-pitfalls`: apply resizes at the start of the frame, `Engine.resize` is called from the window event).
3. **NaN**: `Number.isFinite(__game.player.position.x)`; NaN propagates through `Physics.groundHeight` into the camera and the screen goes black or flickers. Common sources: normalising a zero vector (`dir.normalize()` on a zero-length vector),
   `atan2(0,0)` is fine but division by `Math.hypot` of zero is not, `damp(lambda, dt)` with `dt = 0`. Guard with `lengthSq() < 1e-4` as `Player.dealDamage` does. Search the console for the first `NaN`, add `Number.isFinite` asserts in dev.
4. **Shader**: `THREE.WebGLProgram: Shader Error` lines name the chunk; pink/black mesh = failed program or missing vertex colours; patched material showing the wrong look = `customProgramCacheKey` collision; growth of `info.programs.length` = recompile loop.
5. **Flicker/z-fighting**: coplanar decals (offset 0.1-0.15 m as `Vfx` rings do), shadow acne (`sun.shadow.bias -0.0004`, `normalBias 0.04`), transparent sorting (set `renderOrder`, `depthWrite:false`).
6. **Hitching on first use**: shader compile of a new material variant or first-time geometry creation. Pre-warm during loading (`renderer.compile(scene, camera)` after build, spawn one of each enemy offscreen) rather than mid-fight.
7. **Input/UI**: HUD swallowing pointer events (`#ui-root` must be `pointer-events:none`), pointer lock lost -> pause (see camera-input skill).
8. **Memory growth**: heap sawtooth, `info.memory` rising, DOM node count rising (floating damage numbers/toasts not removed), bus listeners added per frame.

## SwiftShader (headless) vs a real GPU

Cloud/headless Chromium renders with SwiftShader (CPU): expect 1-20 fps. Therefore: pixel output, console errors, draw-call/triangle counts and functional behaviour are valid evidence; **fps and frame times are not**.
Anything timing-based must be driven by state, not wall time: hold keys across several frames, wait on `__game` state with `waitForFunction`, never assert "60 fps". Shadow maps, DPR and post effects cost far more on SwiftShader than on a GPU:
use `quality: 'low'` for long scripted runs (Playwright `addInitScript(() => localStorage.setItem('enchanted-wilds:settings', JSON.stringify({ quality: 'low' })))` before load) and 'medium' for screenshots. If a real-GPU Chromium is available, say so and report its numbers separately.
Launch args: `['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']`.

## Verify by

- Before/after table for the scenario (calls, tris, geoms, textures, programs, heap) in your report; one change per measurement.
- 3 minutes of scripted play (move, fight, die, respawn): heap and `info.memory` flat after warm-up, no console errors, programs stable.
- Switch low/medium/high and reload: all three render the same landmarks.
