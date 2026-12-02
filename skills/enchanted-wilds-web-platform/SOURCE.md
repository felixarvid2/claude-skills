# Source

Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds) from third-party skills. This is **not** an unchanged copy: the text, structure and examples were rewritten for one concrete project (Three.js 0.180 + TypeScript + Vite).

## Upstreams

- [github/awesome-copilot](https://github.com/github/awesome-copilot), commit `248b8a4`, MIT (Copyright GitHub, Inc.). Derived from: `skills/game-engine/SKILL.md`; `skills/game-engine/references/web-apis.md`; `skills/game-engine/references/basics.md`; `skills/game-engine/references/game-control-mechanisms.md`; `skills/game-engine/references/3d-web-games.md`.

## Licences

- `LICENSE-MIT-awesome-copilot`: the unmodified licence text of github/awesome-copilot.

## Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds): what was changed

- Condensed to what applies to a single-page Three.js + DOM game, annotated with what the project already does (rAF via setAnimationLoop, dt clamp 0.05, pointer lock, audio unlock, localStorage try/catch) and the gaps worth closing (visibility pause, context loss, fullscreen, gamepad, safe areas).

## Not ported

The Canvas 2D/asm.js/SVG/IndexedDB/WebRTC/WebSocket chapters, the 2D engine templates, tilemap/platformer assets, algorithms and monetisation material were not carried over.
