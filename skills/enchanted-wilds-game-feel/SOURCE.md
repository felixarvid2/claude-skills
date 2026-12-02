# Source

Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds) from third-party skills. This is **not** an unchanged copy: the text, structure and examples were rewritten for one concrete project (Three.js 0.180 + TypeScript + Vite).

## Upstreams

- [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills), commit `93d39af`, Apache-2.0 (Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors). Derived from: `skills/disciplines/game-feel/SKILL.md`; `skills/disciplines/game-feel/references/feedback-recipes.md`.
- [majidmanzarpour/threejs-game-skills](https://github.com/majidmanzarpour/threejs-game-skills), commit `8cbda8b`, MIT (Copyright (c) 2026 Majid Manzarpour). Derived from: `skills/threejs-gameplay-systems/references/game-feel.md`; `skills/threejs-aaa-vfx-builder/references/vfx-architecture.md (timing grammar only)`.

## Licences

- `LICENSE-APACHE` and `NOTICE`: the unmodified licence text of gamedev-skills/awesome-gamedev-agent-skills.
- `LICENSE-MIT-threejs-game-skills`: the unmodified licence text of majidmanzarpour/threejs-game-skills.

Apache-2.0 notice: this skill is a modified work derived from the Apache-2.0 upstream above. The changes are listed below; the upstream copyright and NOTICE are retained.

## Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds): what was changed

- Rewrote the tier table, hit-stop/trauma-shake/knockback guidance around the values actually in Game.ts, Player.ts, CameraRig.ts and EnemyConfig.ts.
- Added the anticipation/active/recovery readability budget for enemy attacks, an attack checklist, and a tuning protocol that works on SwiftShader.
- Dropped the engine-specific (Godot/Unity) snippets and the TweenManager/FOV-punch/squash code; kept only the principles that fit this code base.

## Not ported

Godot and Unity code, gamepad rumble and the generic tween helper were not carried over.
