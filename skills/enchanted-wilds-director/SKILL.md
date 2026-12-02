---
name: enchanted-wilds-director
description: Entrypoint for working on The Enchanted Wilds (Three.js 0.180 + TypeScript + Vite third-person fantasy action-adventure). Gives the project map, conventions (metres, +Z forward, origin at feet, typed event bus, state.data, file ownership), the build-run-verify loop and which enchanted-wilds-* skill to load next. Use first when asked to build, extend, polish, fix or ship anything in the enchanted-wilds repo, or when unsure which of the sibling skills applies.
---

# The Enchanted Wilds: director

Repo: `github.com/felixarvid2/enchanted-wilds`. Read `docs/ARCHITECTURE.md` (50 lines) and, for scope questions,
`docs/DESIGN_BRIEF.md` (Definition of Done is section 15). Reference art lives in `docs/reference/*.png`: direction,
not assets to copy.

## Non-negotiables

- Colourful stylised fantasy. No sci-fi (no robots, neon, guns, spaceships). Wood, stone, iron, leather, crystals, runes, lanterns.
- Browser-only, no runtime deps beyond `three`. No Rapier: physics is `src/world/Physics.ts` (heightfield + circle/box colliders).
- Everything is procedural: models are `createXxxModel()` factories, audio is WebAudio synthesis, UI icons are SVG in `src/ui/icons.ts`.
  No GLB/MP3/PNG runtime files. Generated art goes through img2threejs (`tools/img2threejs`, submodule).
- Never claim something works because it compiles. Run it (see loop below). Never claim a feature of img2threejs you did not verify in its docs.
- Do not add dependencies without a concrete reason. Keep `npm run build` (= `tsc --noEmit && vite build`) green.

## Conventions (violating these causes the classic bugs)

| Topic | Rule |
|---|---|
| Units | 1 unit = 1 m, Y up. World X/Z in -420..420 (`WORLD_HALF_SIZE`). X = east, -Z = north |
| Models | origin at the feet, centred, **forward = +Z**; `rotation.y = Math.atan2(dx, dz)` faces a direction. Shared geometry/materials via module caches |
| Character frame | the character's LEFT is +X, RIGHT is -X (`src/assets/models/rig.ts`) |
| Cross-system calls | typed bus `bus.emit/on` in `src/core/EventBus.ts` (`GameEvents`). Add the event type first, then emit/listen. Handlers are try/caught |
| Persistent state | only `state.data` (`src/game/GameState.ts`), mutated through `src/game/Progression.ts` (`addItem`, `addCoins`, `addXp`, `setFlag`, `unlockAbility`, `useItem`, `buy`...) |
| Data over code | placed content in `src/world/WorldData.ts`, quests in `src/quests/QuestDB.ts`, items in `src/items/ItemDB.ts`, enemies in `src/enemies/EnemyConfig.ts` |
| Input | gameplay reads `Action`s from `src/core/Input.ts`, never raw keys (touch feeds the same actions) |
| Modes | `loading -> menu -> playing <-> paused/panel/dialogue -> dead -> victory`; `Input.enabled` only in `playing` |
| Time | `Game.frame()` clamps dt to 0.05, hit-stop scales gameplay dt to 0.08x; use `rawDt` for UI/audio/camera feedback |
| Debug | `window.__game` always; `window.__debug = { state, bus, ...Progression }` in dev only |

## File ownership (parallel work)

Split by directory so agents do not collide: `src/world/**` (terrain, regions, props), `src/enemies/**`, `src/player/**` +
`src/combat/**`, `src/ui/**`, `src/audio/**`, `src/vfx/**`, `src/quests/**` + `src/items/**`, `src/assets/**` + `assets-src/**`.
Shared contracts (`EventBus.ts`, `GameState.ts`, `GameApi.ts`, `WorldData.ts` types, `VfxApi.ts`) change first, in one commit, before
consumers. See the `parallel-subagent-builds` skill for waves and checkpoints.

## Which skill when

| Task | Load |
|---|---|
| Player abilities, items, xp, quests end-to-end, gates | `enchanted-wilds-gameplay` |
| Hits feel weak, timings, tuning tables | `enchanted-wilds-game-feel` |
| Spells, slashes, impacts, boss telegraphs | `enchanted-wilds-combat-vfx` |
| Look: lighting, fog, sky, materials, scorecard | `enchanted-wilds-art-direction`, then `enchanted-wilds-shaders` for GLSL |
| HUD, panels, dialogue box, map, touch layout | `enchanted-wilds-ui` |
| New enemy, boss, spawn rules | `enchanted-wilds-enemy-ai` |
| New region content, props, gates, foliage | `enchanted-wilds-world-building` |
| Camera, input, pointer lock, touch | `enchanted-wilds-camera-input` |
| Save version, flags, QuestDB objectives, NPC dialogue | `enchanted-wilds-save-quests-dialogue` |
| Sound for a new event, music, ambience | `enchanted-wilds-audio` |
| New character/prop model | `enchanted-wilds-3d-assets` |
| Icons, canvas textures, reference crops | `enchanted-wilds-2d-assets` |
| Low fps, black screen, NaN, leaks | `enchanted-wilds-performance-debug` |
| Playthrough test, screenshots, release build | `enchanted-wilds-qa-release` |
| Browser APIs (rAF, fullscreen, gamepad, storage) | `enchanted-wilds-web-platform` |

Load only what the task touches; read a skill's `references/` file only when you reach that step.

## The loop (every change)

1. **Plan in one sentence**: which files, which skill. Check `git status`: other agents may be editing.
2. **Contract first** if the change crosses systems (event, `GameApi` member, data table field).
3. **Implement the smallest playable increment** in the owning directory. Keep it data-driven.
4. `npm run typecheck`. Fix all errors in files you own; report others.
5. **Run it**: `npx vite build && npx vite preview --port <free port>` (or dev server if nobody else edits) and drive it with
   Playwright + SwiftShader (`enchanted-wilds-qa-release`). Seed state through `__game`/`__debug`, do not play by hand.
6. **Look at it**: screenshot the region/UI you touched; read the console. For visual work score against the reference image.
7. **Report** what ran and what you saw. If you could not run something, say that.

## Definition of done (from the brief, section 15)

Main menu to ending playable; movement/camera/combat/interaction work; distinct enemies; 4 bosses beatable
(Thornmaw, Prism Colossus, Morwen, Malgrath); regions connected by working gates; main + side quests completable;
inventory/equipment/upgrades work; save + Continue work; map and quest log mirror real state; audio and VFX wired;
every visible button works; production build succeeds; no critical console errors or softlocks.

## Docs hygiene (from the game-docs discipline)

One home per fact: numbers live in code (`EnemyConfig.ts`, `Progression.ts`), `docs/ARCHITECTURE.md` stays under ~80 lines and lists
only what several systems share. Do not create per-feature doc sets; put a one-line note in ARCHITECTURE.md when a new
shared contract appears. Never write TODO lists into docs the user owns.

## Verify by

- A new teammate can answer "where does X live and which event announces it?" from this skill plus ARCHITECTURE.md.
- `grep -rn "Math.random" src/world/regions` finds nothing new (scenery uses the seeded `ctx.rand`).
- Report states: build result, console errors count, what you drove, screenshots viewed.

References: `references/project-map.md` (module-by-module map, key constants).
