# Source

Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds) from third-party skills. This is **not** an unchanged copy: the text, structure and examples were rewritten for one concrete project (Three.js 0.180 + TypeScript + Vite).

## Upstreams

- [majidmanzarpour/threejs-game-skills](https://github.com/majidmanzarpour/threejs-game-skills), commit `8cbda8b`, MIT (Copyright (c) 2026 Majid Manzarpour). Derived from: `skills/threejs-aaa-vfx-builder/SKILL.md`; `skills/threejs-aaa-vfx-builder/references/vfx-architecture.md`; `skills/threejs-aaa-vfx-builder/references/vfx-geometry-and-motion.md`; `skills/threejs-aaa-vfx-builder/references/vfx-shaders-and-textures.md`.

## Licences

- `LICENSE-MIT-threejs-game-skills`: the unmodified licence text of majidmanzarpour/threejs-game-skills.

## Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds): what was changed

- Rewrote the 5-beat choreography and the topology-diversity idea for fantasy effects (slash, bolt, nova, bloom, boss telegraphs) and for the real pooled VfxApi (src/vfx/VfxApi.ts, Vfx.ts), Combat projectiles and enemy Hazards.
- Replaced HDR bloom, depth-texture soft particles, optical post pass and the vfx-kit TypeScript modules by project rules: additive pooled particles, ground telegraphs, no post-processing, no dynamic VFX lights, budgets for SwiftShader.
- references/effect-recipes.md is new (parameter sets read from the code and templates for new effects).

## Not ported

The vfx-kit sources (ImpactPostPass, VfxShaders, VfxGeometry, ProceduralVfxTextures, VfxTimeline) and the composer/depth pre-pass wiring were not ported: the game has no post-processing pipeline and the sci-fi topologies (cyber cages, scanlines, lasers) do not fit the art direction.
