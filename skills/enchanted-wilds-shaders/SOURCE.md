# Source

Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds) from third-party skills. This is **not** an unchanged copy: the text, structure and examples were rewritten for one concrete project (Three.js 0.180 + TypeScript + Vite).

## Upstreams

- [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills), commit `93d39af`, Apache-2.0 (Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors). Derived from: `skills/disciplines/shader-programming/SKILL.md`; `skills/disciplines/shader-programming/references/effects.md`.
- [majidmanzarpour/threejs-game-skills](https://github.com/majidmanzarpour/threejs-game-skills), commit `8cbda8b`, MIT (Copyright (c) 2026 Majid Manzarpour). Derived from: `skills/threejs-aaa-graphics-builder/references/shader-cookbook.md (onBeforeCompile patterns)`.

## Licences

- `LICENSE-APACHE` and `NOTICE`: the unmodified licence text of gamedev-skills/awesome-gamedev-agent-skills.
- `LICENSE-MIT-threejs-game-skills`: the unmodified licence text of majidmanzarpour/threejs-game-skills.

Apache-2.0 notice: this skill is a modified work derived from the Apache-2.0 upstream above. The changes are listed below; the upstream copyright and NOTICE are retained.

## Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds): what was changed

- Rewrote as GLSL for Three.js 0.180 WebGLRenderer only, using the project shaders (foliage wind, terrain splat, water, sky) as the worked examples and the shared timeU uniform convention.
- Added the onBeforeCompile recipe with customProgramCacheKey rules, NaN-safe maths, fog/colour-space rules and a debugging list.
- references/glsl-recipes.md is new (sway, dissolve, rim, pulse, scroll, fog-safe additive, noise helper, splat extension).

## Not ported

Godot shading language, Unity ShaderGraph/HLSL, PixiJS filters and WebGPU/TSL material were dropped.
