# Source

Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds) from third-party skills. This is **not** an unchanged copy: the text, structure and examples were rewritten for one concrete project (Three.js 0.180 + TypeScript + Vite).

## Upstreams

- [majidmanzarpour/threejs-game-skills](https://github.com/majidmanzarpour/threejs-game-skills), commit `8cbda8b`, MIT (Copyright (c) 2026 Majid Manzarpour). Derived from: `skills/threejs-debug-profiler/SKILL.md`; `skills/threejs-debug-profiler/references/debug-playbook.md`; `skills/threejs-aaa-graphics-builder/references/technical-art.md (budget table)`.
- [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills), commit `93d39af`, Apache-2.0 (Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors). Derived from: `skills/disciplines/performance-optimization/SKILL.md`; `skills/disciplines/performance-optimization/references/profiling-and-budgets.md`.

## Licences

- `LICENSE-MIT-threejs-game-skills`: the unmodified licence text of majidmanzarpour/threejs-game-skills.
- `LICENSE-APACHE` and `NOTICE`: the unmodified licence text of gamedev-skills/awesome-gamedev-agent-skills.

Apache-2.0 notice: this skill is a modified work derived from the Apache-2.0 upstream above. The changes are listed below; the upstream copyright and NOTICE are retained.

## Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds): what was changed

- Rewritten for this code base: renderer.info capture via __game, budgets and quality tiers, known per-frame allocation hot spots, disposal rules for shared caches, ordered triage for black screen/NaN/shader/hitch/memory, and what SwiftShader numbers mean.
- Dropped HDR-bloom/depth-feedback/Mixamo/GLB debugging that does not apply (no post-processing, no GLB).

## Not ported

The __THREE_GAME_DIAGNOSTICS__ object, Godot/Unity profilers and headless CPU frame-time scripts were not ported.
