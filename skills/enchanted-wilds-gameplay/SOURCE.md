# Source

Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds) from third-party skills. This is **not** an unchanged copy: the text, structure and examples were rewritten for one concrete project (Three.js 0.180 + TypeScript + Vite).

## Upstreams

- [majidmanzarpour/threejs-game-skills](https://github.com/majidmanzarpour/threejs-game-skills), commit `8cbda8b`, MIT (Copyright (c) 2026 Majid Manzarpour). Derived from: `skills/threejs-gameplay-systems/SKILL.md`; `skills/threejs-gameplay-systems/references/genre-design.md`; `skills/threejs-gameplay-systems/references/physics-engine-selection.md`.
- [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills), commit `93d39af`, Apache-2.0 (Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors). Derived from: `skills/genres/rpg/SKILL.md`; `skills/genres/rpg/references/stats-combat-quests.md`; `skills/disciplines/physics-tuning/SKILL.md`.

## Licences

- `LICENSE-MIT-threejs-game-skills`: the unmodified licence text of majidmanzarpour/threejs-game-skills.
- `LICENSE-APACHE` and `NOTICE`: the unmodified licence text of gamedev-skills/awesome-gamedev-agent-skills.

Apache-2.0 notice: this skill is a modified work derived from the Apache-2.0 upstream above. The changes are listed below; the upstream copyright and NOTICE are retained.

## Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds): what was changed

- Rewrote the design-brief/core-loop contract as the actual Enchanted Wilds loop with the real player constants, ability table, progression formulas and combat numbers read from src/player/Player.ts, src/game/Progression.ts and src/items/ItemDB.ts.
- Replaced the generic RPG formula advice by the project formulas (damage ratio 100/(100+10*def), xp curve 60*L^1.55) plus a balance reference (references/balance-tables.md).
- Added end-to-end recipes for adding a quest, item, ability, region or gate through the data tables, and a progression-path checklist for the main chain.
- Physics tuning is reduced to the notes that apply to the custom heightfield + collider physics (no Rapier).

## Not ported

The Vite scaffold generator, Rapier setup, fixed-timestep/CCD material, collision-layer matrices, Godot/Unity code and the headless physics probes were dropped: the project has custom physics and no such tooling.
