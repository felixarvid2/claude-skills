# Source

Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds) from third-party skills. This is **not** an unchanged copy: the text, structure and examples were rewritten for one concrete project (Three.js 0.180 + TypeScript + Vite).

## Upstreams

- [majidmanzarpour/threejs-game-skills](https://github.com/majidmanzarpour/threejs-game-skills), commit `8cbda8b`, MIT (Copyright (c) 2026 Majid Manzarpour). Derived from: `skills/threejs-qa-release/SKILL.md`; `skills/threejs-qa-release/references/release-checks.md`; `skills/threejs-qa-release/references/playtest-bot.md`; `skills/threejs-qa-release/references/visual-test-harness.md`.
- [github/awesome-copilot](https://github.com/github/awesome-copilot), commit `248b8a4`, MIT (Copyright GitHub, Inc.). Derived from: `skills/game-engine/references/game-publishing.md (self-hosting / portals sections)`.

## Licences

- `LICENSE-MIT-threejs-game-skills`: the unmodified licence text of majidmanzarpour/threejs-game-skills.
- `LICENSE-MIT-awesome-copilot`: the unmodified licence text of github/awesome-copilot.

## Rewritten for The Enchanted Wilds (github.com/felixarvid2/enchanted-wilds): what was changed

- Rewrote as a concrete Playwright + SwiftShader playthrough for The Enchanted Wilds: production preview, seeded localStorage save fixtures per stage, driving through __game/__debug, per-region screenshots, console-error gate, boss/combat/UI/mobile/persistence passes.
- Made the brief Definition of Done a release checklist; added static-hosting notes for base "./" (sub-path test, GitHub Pages, itch.io zip, artifact pointer).
- references/playthrough.md is new (fixtures table and script skeleton). Publishing sections about monetisation, promotion and native stores were left out.

## Not ported

inspect-threejs-canvas.mjs, the evidence-manifest checker, the visual-regression/bot templates, promotion and monetisation chapters were not ported.
