# Source

Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds) from third-party skills. This is **not** an unchanged copy: the text, structure and examples were rewritten for one concrete project (Three.js 0.180 + TypeScript + Vite).

## Upstreams

- [majidmanzarpour/threejs-game-skills](https://github.com/majidmanzarpour/threejs-game-skills), commit `8cbda8b`, MIT (Copyright (c) 2026 Majid Manzarpour). Derived from: `skills/threejs-game-director/SKILL.md`; `skills/threejs-game-director/references/asset-recovery.md`; `skills/threejs-game-director/references/evidence-manifest.md`.
- [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills), commit `93d39af`, Apache-2.0 (Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors). Derived from: `skills/workflows/game-docs/SKILL.md`; `skills/workflows/game-docs/references/doc-rules.md`.

## Licences

- `LICENSE-MIT-threejs-game-skills`: the unmodified licence text of majidmanzarpour/threejs-game-skills.
- `LICENSE-APACHE` and `NOTICE`: the unmodified licence text of gamedev-skills/awesome-gamedev-agent-skills.

Apache-2.0 notice: this skill is a modified work derived from the Apache-2.0 upstream above. The changes are listed below; the upstream copyright and NOTICE are retained.

## Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds): what was changed

- Replaced the generic nine-sibling router with a router for the seventeen enchanted-wilds-* skills.
- Added the project map, conventions (metres, +Z forward, feet origin, left = +X, event bus, state.data, data tables), file-ownership split for parallel agents and the real build-run-verify loop (npm scripts, Playwright + SwiftShader).
- Reduced the game-docs workflow to a short "one home per fact / no per-feature doc sets" rule for docs/ARCHITECTURE.md; replaced the generic Definition of Done by the one in docs/DESIGN_BRIEF.md.
- references/project-map.md is new (module map, region table, key constants read from the code).

## Not ported

The evidence-manifest/check_evidence.py tooling, credential probing for Tripo/ElevenLabs/Gemini, the "premium/AAA" scope rules and the doc-checker script were not ported (they depend on removed paid APIs or on a scaffold this project does not use).
