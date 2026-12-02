# Source

Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds) from third-party skills. This is **not** an unchanged copy: the text, structure and examples were rewritten for one concrete project (Three.js 0.180 + TypeScript + Vite).

## Upstreams

- [majidmanzarpour/threejs-game-skills](https://github.com/majidmanzarpour/threejs-game-skills), commit `8cbda8b`, MIT (Copyright (c) 2026 Majid Manzarpour). Derived from: `skills/threejs-3d-generator/SKILL.md`; `skills/threejs-3d-generator/references/threejs-integration.md`; `skills/threejs-3d-generator/references/api-notes.md`.
- [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills), commit `93d39af`, Apache-2.0 (Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors). Derived from: `skills/disciplines/create-game-assets/SKILL.md`; `skills/disciplines/create-game-assets/references/three-d-pipeline.md`; `skills/disciplines/create-game-assets/references/provenance.md`.

## Licences

- `LICENSE-MIT-threejs-game-skills`: the unmodified licence text of majidmanzarpour/threejs-game-skills.
- `LICENSE-APACHE` and `NOTICE`: the unmodified licence text of gamedev-skills/awesome-gamedev-agent-skills.

Apache-2.0 notice: this skill is a modified work derived from the Apache-2.0 upstream above. The changes are listed below; the upstream copyright and NOTICE are retained.

## Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds): what was changed

- Replaced the Tripo text/image-to-GLB workflow by the img2threejs pipeline used in this repo, with the commands verified against tools/img2threejs (state gate, forge stages, generate.sh, validate-assets.mjs) and the assets-src/src/assets layout.
- Added the runtime model contract (units, feet origin, +Z forward, left = +X, CharacterModel/CharacterPose, sockets, collision) and hand-refinement rules.
- Meshy text/image-to-3D is described as an optional add-on with guardrails; provenance and cleanup checklists were adapted from create-game-assets.

## Not ported

threejs_3d_asset.py (Tripo API client), rigging/retarget/decimation/conversion commands, FBX/Mixamo hips and GLTFLoader import notes were dropped (no GLB assets in the runtime).
