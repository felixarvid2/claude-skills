# Source

Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds) from third-party skills. This is **not** an unchanged copy: the text, structure and examples were rewritten for one concrete project (Three.js 0.180 + TypeScript + Vite).

## Upstreams

- [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills), commit `93d39af`, Apache-2.0 (Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors). Derived from: `skills/disciplines/save-systems/SKILL.md`; `skills/disciplines/save-systems/references/versioning-and-migration.md`; `skills/disciplines/dialogue-systems/SKILL.md`; `skills/disciplines/dialogue-systems/references/runner.md`.

## Licences

- `LICENSE-APACHE` and `NOTICE`: the unmodified licence text of gamedev-skills/awesome-gamedev-agent-skills.

Apache-2.0 notice: this skill is a modified work derived from the Apache-2.0 upstream above. The changes are listed below; the upstream copyright and NOTICE are retained.

## Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds): what was changed

- Documented the real versioned localStorage save (GameState, SaveSystem.migrate), the flag naming table, QuestDB objective types/stepFlags and the code-built dialogue nodes.
- Added change procedures (additive vs breaking save changes), an add-a-quest checklist and a softlock/completability review that found real risks (counted kills vs spawn totals).

## Not ported

Atomic file writes, slots, Ink/Yarn/JSON-graph runners and localisation tables were dropped (the game uses localStorage and code-built dialogue); a hardening suggestion remains noted.
