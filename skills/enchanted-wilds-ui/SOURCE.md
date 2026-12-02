# Source

Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds) from third-party skills. This is **not** an unchanged copy: the text, structure and examples were rewritten for one concrete project (Three.js 0.180 + TypeScript + Vite).

## Upstreams

- [majidmanzarpour/threejs-game-skills](https://github.com/majidmanzarpour/threejs-game-skills), commit `8cbda8b`, MIT (Copyright (c) 2026 Majid Manzarpour). Derived from: `skills/threejs-game-ui-designer/SKILL.md`; `skills/threejs-game-ui-designer/references/ui-patterns.md`.
- [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills), commit `93d39af`, Apache-2.0 (Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors). Derived from: `skills/disciplines/game-ui-ux/SKILL.md`.

## Licences

- `LICENSE-MIT-threejs-game-skills`: the unmodified licence text of majidmanzarpour/threejs-game-skills.
- `LICENSE-APACHE` and `NOTICE`: the unmodified licence text of gamedev-skills/awesome-gamedev-agent-skills.

Apache-2.0 notice: this skill is a modified work derived from the Apache-2.0 upstream above. The changes are listed below; the upstream copyright and NOTICE are retained.

## Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds): what was changed

- Rewritten (not copied) for the DOM/CSS interface in #ui-root: file roles, mode-driven visibility, event-driven HUD updates, the GameApi contract, responsive breakpoints, touch controls and keyboard rules from the real code.
- Added the add-a-HUD-element/panel procedure, the UI harness workflow and a Playwright click-through for the real menu buttons.

## Not ported

Engine-neutral Godot/Unity UI material, controller-glyph tables and canvas-HUD techniques were not carried over. The unchanged upstream copies remain available as the separate skills game-ui-ux and threejs-game-ui-designer.
