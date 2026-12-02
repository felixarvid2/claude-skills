# Source

Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds) from third-party skills. This is **not** an unchanged copy: the text, structure and examples were rewritten for one concrete project (Three.js 0.180 + TypeScript + Vite).

## Upstreams

- [gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills), commit `93d39af`, Apache-2.0 (Copyright 2026 Abhishek Barali and the awesome-gamedev-agent-skills contributors). Derived from: `skills/disciplines/camera-systems/SKILL.md`; `skills/disciplines/camera-systems/references/follow-and-framing.md`; `skills/disciplines/input-systems/SKILL.md`; `skills/disciplines/input-systems/references/buffering-and-accessibility.md`.

## Licences

- `LICENSE-APACHE` and `NOTICE`: the unmodified licence text of gamedev-skills/awesome-gamedev-agent-skills.

Apache-2.0 notice: this skill is a modified work derived from the Apache-2.0 upstream above. The changes are listed below; the upstream copyright and NOTICE are retained.

## Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds): what was changed

- Documented the real CameraRig (orbit, damped follow, obstruction ray, lock-on, shake, snap) and Input/TouchControls action layer with pointer-lock, dialogue and touch rules.
- Kept the general principles (frame-rate independent smoothing, radial deadzones, edge vs held, buffering, rebinding conflicts, accessibility) as short project-specific notes and added a gamepad plan.

## Not ported

Godot/Unity/Cinemachine code, 2D camera deadzone/look-ahead and Steam Input notes were dropped.
