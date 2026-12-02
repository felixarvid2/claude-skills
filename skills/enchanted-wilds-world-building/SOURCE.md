# Source

Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds) from third-party skills. This is **not** an unchanged copy: the text, structure and examples were rewritten for one concrete project (Three.js 0.180 + TypeScript + Vite).

## Upstreams

- [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills), commit `93d39af`, Apache-2.0 (Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors). Derived from: `skills/disciplines/level-design/SKILL.md`; `skills/disciplines/level-design/references/pacing-and-flow.md`; `skills/disciplines/procedural-gen/SKILL.md`; `skills/disciplines/procedural-gen/references/noise.md`.

## Licences

- `LICENSE-APACHE` and `NOTICE`: the unmodified licence text of gamedev-skills/awesome-gamedev-agent-skills.

Apache-2.0 notice: this skill is a modified work derived from the Apache-2.0 upstream above. The changes are listed below; the upstream copyright and NOTICE are retained.

## Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds): what was changed

- Rewrote around WorldData.ts, Terrain.ts zones/corridors/ridges, registerWorldBlockers clearances, region builders, colliders and the seeded sample()/Scatter/StaticBatch toolbox.
- Kept the level-design checks (metrics from the real controller, pacing, soft-lock review) and the seeded-RNG rules from procedural-gen, with reachability/quest audit recipes in references/placement-checklist.md.

## Not ported

Dungeon/WFC/cellular-automata generators, Godot CSG blockout and the headless jump-measurement script were dropped (the world is hand-laid and analytic).
