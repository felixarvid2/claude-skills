# Source

Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds) from third-party skills. This is **not** an unchanged copy: the text, structure and examples were rewritten for one concrete project (Three.js 0.180 + TypeScript + Vite).

## Upstreams

- [majidmanzarpour/threejs-game-skills](https://github.com/majidmanzarpour/threejs-game-skills), commit `8cbda8b`, MIT (Copyright (c) 2026 Majid Manzarpour). Derived from: `skills/threejs-audio-generator/SKILL.md`; `skills/threejs-audio-generator/references/audio-workflows.md`.
- [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills), commit `93d39af`, Apache-2.0 (Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors). Derived from: `skills/disciplines/audio-design/SKILL.md`; `skills/disciplines/audio-design/references/adaptive-music.md`.

## Licences

- `LICENSE-MIT-threejs-game-skills`: the unmodified licence text of majidmanzarpour/threejs-game-skills.
- `LICENSE-APACHE` and `NOTICE`: the unmodified licence text of gamedev-skills/awesome-gamedev-agent-skills.

Apache-2.0 notice: this skill is a modified work derived from the Apache-2.0 upstream above. The changes are listed below; the upstream copyright and NOTICE are retained.

## Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds): what was changed

- Replaced the ElevenLabs file-generation workflow by the project architecture: procedural WebAudio (buses, compressor, voice cap, per-key throttle, reverb send, generative music with lookahead, ambience crossfades, autoplay unlock).
- Kept the audio-matrix idea, variation/ducking rules and the Web Audio manager shape as rules and an add-a-sound-for-an-event procedure.
- fal.ai audio is described only as an optional add-on with guardrails (provenance, voice cap, fallbacks, no keys).

## Not ported

threejs_audio_asset.py and all ElevenLabs commands, voice conversion/isolation, AudioBuffer loaders and Godot/Unity bus code were not ported.
