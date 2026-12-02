# Source

Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds) from third-party skills. This is **not** an unchanged copy: the text, structure and examples were rewritten for one concrete project (Three.js 0.180 + TypeScript + Vite).

## Upstreams

- [majidmanzarpour/threejs-game-skills](https://github.com/majidmanzarpour/threejs-game-skills), commit `8cbda8b`, MIT (Copyright (c) 2026 Majid Manzarpour). Derived from: `skills/threejs-image-generator/SKILL.md`.
- [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills), commit `93d39af`, Apache-2.0 (Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors). Derived from: `skills/disciplines/create-game-assets/SKILL.md`; `skills/disciplines/create-game-assets/references/raster-pipeline.md`; `skills/disciplines/create-game-assets/references/art-direction.md`.

## Licences

- `LICENSE-MIT-threejs-game-skills`: the unmodified licence text of majidmanzarpour/threejs-game-skills.
- `LICENSE-APACHE` and `NOTICE`: the unmodified licence text of gamedev-skills/awesome-gamedev-agent-skills.

Apache-2.0 notice: this skill is a modified work derived from the Apache-2.0 upstream above. The changes are listed below; the upstream copyright and NOTICE are retained.

## Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds): what was changed

- Replaced the Gemini image-generation workflow by the project defaults: procedural SVG icons (src/ui/icons.ts), canvas textures/sprites, map art from game data and reference crops for img2threejs.
- Added an icon checklist and canvas texture rules; fal.ai and pollinations image generation are an optional add-on with originality, no-copying, licensing and provenance guardrails.

## Not ported

generate_image.py (Gemini client), model/resolution tables, raster QA recipes for sprite sheets/pixel art and tile pipelines were not ported.
