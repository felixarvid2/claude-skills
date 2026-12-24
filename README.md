# claude-skills

Claude Code skills from my projects. Copy a folder from `skills/` to `~/.claude/skills/` (all projects) or
`<repo>/.claude/skills/` (one project).

| Skill | For | Use |
| --- | --- | --- |
| [rtx-remix-legacy-mod](skills/rtx-remix-legacy-mod/SKILL.md) | any RTX Remix mod of an old game, esp. Linux/Proton | Remix API lights, bridge stalls vs crashes, matching the original look, animated textures |
| [idtech2-engine-hooking](skills/idtech2-engine-hooking/SKILL.md) | Quake 2-engine games | Ghidra MCP workflow, byte-signature hooks, structs and render flags |
| [anox-ab-measure](skills/anox-ab-measure/SKILL.md) | [anoxrtx](https://github.com/felixarvid2/anoxrtx) | measure Remix vs the original renderer, set exposure bias / character fill light |
| [anox-game-test](skills/anox-game-test/SKILL.md) | [anoxrtx](https://github.com/felixarvid2/anoxrtx) | run the game in the test rig and collect evidence |
| [threejs-web-game-pitfalls](skills/threejs-web-game-pitfalls/SKILL.md) | any three.js/WebGL browser game | black flashes from resizing, sprites clipping into walls, UI left over between view modes, shader patching |
| [playwright-webgl-testing](skills/playwright-webgl-testing/SKILL.md) | any WebGL browser game in a headless container | SwiftShader setup, driving the game, desktop/mobile layout and tap checks, one-frame glitches, regression tests, README screenshots |
| [krabba-passet-release](skills/krabba-passet-release/SKILL.md) | [Krabba-passet](https://github.com/felixarvid2/Krabba-passet) | version bump checklist, test suite, republishing the artifact, releases with a zip |
| [parallel-subagent-builds](skills/parallel-subagent-builds/SKILL.md) | any large feature in one repo | split work across parallel subagents: shared contracts first, file ownership, waves, checkpoints |
| [claude-artifact-game-publish](skills/claude-artifact-game-publish/SKILL.md) | Vite/Three.js web games | build and publish a game as a claude.ai artifact, CSP pitfalls, updating in place |
| [mobile-portrait-game-ui](skills/mobile-portrait-game-ui/SKILL.md) | browser games, esp. on phones | audit and fix portrait UI (thumb zone, 44 px targets, panel stack, Back button, confirm sheets) plus game-UI rules for every viewport: hierarchy, stable layout, event-driven HUD, gamepad focus, accessibility |
| [game-ui-ux](skills/game-ui-ux/SKILL.md) | any game (third-party, Apache-2.0) | engine-neutral HUD/menu layout, scaling, safe areas, focus navigation, screen stack |
| [threejs-game-ui-designer](skills/threejs-game-ui-designer/SKILL.md) | three.js games (third-party, MIT) | HUD/menu workflow, UI states, zones, touch controls, text fit |
| [free-game-asset-pipeline](skills/free-game-asset-pipeline/SKILL.md) | web games | CC0 models, textures, audio (Kenney, Quaternius, Poly Haven, ambientCG), import, paid-generation guardrails |
| [cloud-session-github-ops](skills/cloud-session-github-ops/SKILL.md) | Claude Code cloud sessions | pushes, releases without tag pushes, new repos, splitting repos, secret checks |
| [autonomous-github-release](skills/autonomous-github-release/SKILL.md) | any GitHub repo, incl. Claude Code cloud sessions | cut a release on your own: version, notes since the last release, a notes-file PR that triggers the release workflow (template included), verify the assets |
| [ashfall-region-pipeline](skills/ashfall-region-pipeline/SKILL.md) | [Ashfall](https://github.com/felixarvid2/Ashfall) | how a region or game phase is planned, built, tested and shipped |
| [humanizer-sv](skills/humanizer-sv/SKILL.md) | Swedish text | rewrite Swedish text so it reads as human and scores low in AI detectors: measured rules (concreteness, V2 word order, rhythm, Swedish AI phrases and typography), a checker script and a runner for four free detectors |
| [rattle-linux-apps](skills/rattle-linux-apps/SKILL.md) | programs in [Rattle](https://github.com/anthropics/rattle), Anthropic's Rust-like language | build the compiler from source and resume it, the Rust dialect and what it refuses, call C libraries, check with rustc first, run tests without Bazel, package; scripts included |
| [enchanted-wilds-director](skills/enchanted-wilds-director/SKILL.md) | [The Enchanted Wilds](https://github.com/felixarvid2/enchanted-wilds) | entrypoint: project map, conventions (metres, +Z forward, event bus, state.data, file ownership), build-run-verify loop, which sibling skill to load |
| [enchanted-wilds-gameplay](skills/enchanted-wilds-gameplay/SKILL.md) | [The Enchanted Wilds](https://github.com/felixarvid2/enchanted-wilds) | player controller (combo, heavy, dodge i-frames, abilities, mana), progression numbers, adding a quest/item/ability/region through the data tables, progression-path checklist |
| [enchanted-wilds-game-feel](skills/enchanted-wilds-game-feel/SKILL.md) | [The Enchanted Wilds](https://github.com/felixarvid2/enchanted-wilds) | hit-stop, shake, knockback tiers with the real values; telegraph timing (anticipation, active, recovery) and an enemy-attack readability checklist |
| [enchanted-wilds-combat-vfx](skills/enchanted-wilds-combat-vfx/SKILL.md) | [The Enchanted Wilds](https://github.com/felixarvid2/enchanted-wilds) | spells, slashes, impacts and boss telegraphs through the pooled VfxApi: 5-beat choreography, distinct silhouettes, budgets |
| [enchanted-wilds-art-direction](skills/enchanted-wilds-art-direction/SKILL.md) | [The Enchanted Wilds](https://github.com/felixarvid2/enchanted-wilds) | colourful stylised fantasy look: region moods (light, fog, sky), vertex-colour/instancing toolbox, 10-category scorecard against docs/reference |
| [enchanted-wilds-shaders](skills/enchanted-wilds-shaders/SKILL.md) | [The Enchanted Wilds](https://github.com/felixarvid2/enchanted-wilds) | GLSL via onBeforeCompile/ShaderMaterial: wind sway, water, terrain splat, sky, shared time uniform, customProgramCacheKey, NaN-safe maths |
| [enchanted-wilds-ui](skills/enchanted-wilds-ui/SKILL.md) | [The Enchanted Wilds](https://github.com/felixarvid2/enchanted-wilds) | DOM/CSS HUD, panels, dialogue, map and touch layout; event-driven updates, GameApi contract, Playwright click-through |
| [enchanted-wilds-enemy-ai](skills/enchanted-wilds-enemy-ai/SKILL.md) | [The Enchanted Wilds](https://github.com/felixarvid2/enchanted-wilds) | data-driven enemy archetypes and generator-scripted bosses: state machine, telegraphs, attack slots, leash/sleep, freeze, new-enemy checklist |
| [enchanted-wilds-world-building](skills/enchanted-wilds-world-building/SKILL.md) | [The Enchanted Wilds](https://github.com/felixarvid2/enchanted-wilds) | WorldData placement and clearances, corridors/gates, colliders and platforms, seeded foliage scatter, reachability and soft-lock checks |
| [enchanted-wilds-camera-input](skills/enchanted-wilds-camera-input/SKILL.md) | [The Enchanted Wilds](https://github.com/felixarvid2/enchanted-wilds) | CameraRig (orbit, obstruction ray, lock-on, shake), action-based Input, pointer-lock pitfalls, TouchControls for Android |
| [enchanted-wilds-save-quests-dialogue](skills/enchanted-wilds-save-quests-dialogue/SKILL.md) | [The Enchanted Wilds](https://github.com/felixarvid2/enchanted-wilds) | versioned localStorage save and migration, flag naming (chest_, switch_, loc_, gate_, boss_), QuestDB objectives, dialogue nodes, softlock review |
| [enchanted-wilds-audio](skills/enchanted-wilds-audio/SKILL.md) | [The Enchanted Wilds](https://github.com/felixarvid2/enchanted-wilds) | procedural WebAudio: buses, voice cap, throttling, generative music with lookahead, ambience crossfades, autoplay unlock, adding a sound for an event |
| [enchanted-wilds-3d-assets](skills/enchanted-wilds-3d-assets/SKILL.md) | [The Enchanted Wilds](https://github.com/felixarvid2/enchanted-wilds) | img2threejs workflow with the real forge commands, assets-src layout, generated vs hand-refined factories, rig/pose contract, validation; optional Meshy |
| [enchanted-wilds-2d-assets](skills/enchanted-wilds-2d-assets/SKILL.md) | [The Enchanted Wilds](https://github.com/felixarvid2/enchanted-wilds) | procedural SVG icons, canvas textures, reference crops; optional fal.ai/pollinations image generation with originality and licensing guardrails |
| [enchanted-wilds-performance-debug](skills/enchanted-wilds-performance-debug/SKILL.md) | [The Enchanted Wilds](https://github.com/felixarvid2/enchanted-wilds) | renderer.info budgets, instancing, disposal, per-frame allocations, quality tiers, black-screen/NaN/shader triage, SwiftShader vs GPU |
| [enchanted-wilds-qa-release](skills/enchanted-wilds-qa-release/SKILL.md) | [The Enchanted Wilds](https://github.com/felixarvid2/enchanted-wilds) | Playwright playthrough on SwiftShader with seeded saves, screenshots per region, console-error gate, production build, static hosting with base ./ |
| [enchanted-wilds-web-platform](skills/enchanted-wilds-web-platform/SKILL.md) | [The Enchanted Wilds](https://github.com/felixarvid2/enchanted-wilds) | browser platform notes: rAF/dt, pointer lock, fullscreen, visibility and context loss, gamepad, audio unlock, localStorage, mobile viewport |

The two `anox-*` skills use tools in the anoxrtx repo (`tools/rigsession.sh`, `anoxcheck.py`, `ab_ev.py`);
their source of truth is that repo's `.claude/skills/`. The general skills come from one project (Anachronox):
treat the examples as a checklist to re-check, not as facts for every game.

`krabba-passet-release` is specific to the game's source in [felixarvid2/test](https://github.com/felixarvid2/test)
(`natverksspel/`); its source of truth, like the two general three.js/Playwright skills, is that repo's
`.claude/skills/` (`playwright-webgl-testing` is also kept in Ashfall, merged from both projects). The general skills come from one project: re-check versions and paths before relying on them.

`rattle-linux-apps` comes from the calendar in [LFS-programs](https://github.com/felixarvid2/LFS-programs) (`rattle/`), built without proofs.
Rattle's own repo has skills for contracts and proofs. Versions and times are for the commit that the skill names.

`game-ui-ux` and `threejs-game-ui-designer` are third-party skills, copied with their licences; each folder's
`SOURCE.md` names the upstream repo and commit.

The game skills come from [Ashfall](https://github.com/felixarvid2/Ashfall), whose `.claude/skills/` is their source of
truth; `ashfall-region-pipeline` is specific to that repo, the others are general.

The 17 `enchanted-wilds-*` skills are project-specific rewrites for [The Enchanted Wilds](https://github.com/felixarvid2/enchanted-wilds), built from three third-party sources:
[majidmanzarpour/threejs-game-skills](https://github.com/majidmanzarpour/threejs-game-skills) (MIT),
[gamedev-skills/awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) (Apache-2.0) and
[github/awesome-copilot](https://github.com/github/awesome-copilot) `game-engine` (MIT). Overlapping upstream skills were merged into one skill per topic and the text
was rewritten against that project's real code; each folder's `SOURCE.md` lists the upstream paths, commits and exactly what was changed, and carries the upstream licence file(s)
(`LICENSE-MIT-*`, `LICENSE-APACHE` + `NOTICE`). Start with `enchanted-wilds-director`: it is the entrypoint and tells you which sibling to load. Paid-API tooling from the upstreams
(Tripo, ElevenLabs, Gemini) was dropped; the optional Meshy/fal.ai/pollinations notes are add-ons only. File paths and numbers in these skills were read from the game's source at the time
of writing: re-check them when the code changes.
