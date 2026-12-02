# Source

Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds) from third-party skills. This is **not** an unchanged copy: the text, structure and examples were rewritten for one concrete project (Three.js 0.180 + TypeScript + Vite).

## Upstreams

- [majidmanzarpour/threejs-game-skills](https://github.com/majidmanzarpour/threejs-game-skills), commit `8cbda8b`, MIT (Copyright (c) 2026 Majid Manzarpour). Derived from: `skills/threejs-aaa-graphics-builder/SKILL.md`; `skills/threejs-aaa-graphics-builder/references/technical-art.md`; `skills/threejs-aaa-graphics-builder/references/visual-scorecard.md`; `skills/threejs-aaa-graphics-builder/references/authoring-recipes.md`.
- [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills), commit `93d39af`, Apache-2.0 (Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors). Derived from: `skills/web-engines/threejs-scene-setup/SKILL.md`; `skills/web-engines/threejs-materials-lighting/SKILL.md`.

## Licences

- `LICENSE-MIT-threejs-game-skills`: the unmodified licence text of majidmanzarpour/threejs-game-skills.
- `LICENSE-APACHE` and `NOTICE`: the unmodified licence text of gamedev-skills/awesome-gamedev-agent-skills.

Apache-2.0 notice: this skill is a modified work derived from the Apache-2.0 upstream above. The changes are listed below; the upstream copyright and NOTICE are retained.

## Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds): what was changed

- Rewrote for the colourful stylised fantasy brief: region mood table (read from src/world/Environment.ts), renderer set-up facts, material roles, vertex-colour Builder/Scatter/StaticBatch/Culler instancing workflow and a lighting recipe.
- Adapted the 10-category scorecard to the five regions and docs/reference images (references/scorecard.md with procedure, calibration, measured signals and report format).
- Removed sci-fi examples (hover bikes, cockpits, neon trim), the paid-generation asset sourcing, HDR bloom/RoomEnvironment advice and the import-map/no-bundler scene setup.

## Not ported

The scorecard anchor images, the shader cookbook (replaced by enchanted-wilds-shaders), the canvas inspector and the no-bundler/CDN scene setup were not ported.
