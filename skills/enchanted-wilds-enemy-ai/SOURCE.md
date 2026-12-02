# Source

Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds) from third-party skills. This is **not** an unchanged copy: the text, structure and examples were rewritten for one concrete project (Three.js 0.180 + TypeScript + Vite).

## Upstreams

- [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills), commit `93d39af`, Apache-2.0 (Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors). Derived from: `skills/disciplines/game-ai/SKILL.md`; `skills/disciplines/game-ai/references/fsm-perception-steering.md`; `skills/disciplines/ai-behavior-trees-utility-ai/SKILL.md`; `skills/disciplines/ai-behavior-trees-utility-ai/references/utility-ai-system.md`.

## Licences

- `LICENSE-APACHE` and `NOTICE`: the unmodified licence text of gamedev-skills/awesome-gamedev-agent-skills.

Apache-2.0 notice: this skill is a modified work derived from the Apache-2.0 upstream above. The changes are listed below; the upstream copyright and NOTICE are retained.

## Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds): what was changed

- Documented the project architecture instead: data-driven EnemyConfig/AttackDef, the Enemy state machine, attack slots, stagger/poise/freeze, boss generator scripts with phases and arenas, spawn/reset rules.
- Kept the useful general rules (hysteresis, perception order, anti-flicker/cheese, utility scoring) in references/ai-patterns.md, rewritten for TypeScript and this code base.
- Added a new-enemy checklist and verification recipes using __game.enemies.spawnSummon.

## Not ported

Behaviour-tree runtime, GOAP, A*/navmesh/flow-field pathfinding and the Godot/Unity code were dropped: enemies steer directly and bosses use generator scripts.
