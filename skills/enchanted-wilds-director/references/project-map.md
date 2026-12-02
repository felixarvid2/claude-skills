# Project map and key constants

Paths are relative to the enchanted-wilds repo. "Check current code" marks parts other agents were still changing.

## World layout (`src/core/types.ts` `REGIONS`, `docs/ARCHITECTURE.md`)

| Region | Centre (x,z) | Radius | Gate / entry |
|---|---|---|---|
| Emerald Forest `forest` | (0, 250) | 150 | start (0, 330); Bramble Gate (0, 128) opens after Thornmaw |
| Sunflower Plains `plains` | (0, 20) | 140 | Willowmere hub, flat radius ~35 |
| Crystal Valley `valley` | (270, -10) | 140 | Crystal Gate (140, -1); Seal (330, -10) -> Colossus arena (358, -10) |
| Forgotten Swamp `swamp` | (-270, -10) | 140 | Fog gate (-140, -1) needs Sunlit Lantern; temple door (-332, -10) -> Morwen (-358, -10) |
| Enchanted Castle `castle` | (0, -270) | 130 | plateau 16 m; gate (0, -150) needs both sigils; throne door (0, -275) -> Malgrath (0, -310) |

Corridors between regions: `CORRIDORS` in `src/world/Terrain.ts`. Gates: `DOORS` in `src/world/WorldData.ts`.

## Modules

| Path | What it owns | Entry points |
|---|---|---|
| `src/main.ts` | boot, `window.__game`, dev `__debug` | |
| `src/core/Engine.ts` | renderer (ACES, PCFSoft shadows, DPR by quality), scene, camera (fov 60, far 600-900), sun + hemi, `applyQuality`, `followShadow`, `disposeObject` | |
| `src/core/Input.ts` | `Action` set, key bindings, pointer lock, `pressVirtual/setVirtualAxis/addLook` for touch | `wasPressed/isDown/consume` |
| `src/core/TouchControls.ts` | stick + buttons for coarse pointers | `TouchControls.supported()` |
| `src/core/Settings.ts` | volumes, quality, sensitivity; `saveSettings(patch)` emits `settings:changed` | |
| `src/core/noise.ts` | `mulberry32`, `fbm`, `smoothstep`, `damp`, `angleDiff` | |
| `src/game/Game.ts` | loop, mode machine, dialogue/panel flow, autosave (45 s), death/respawn, victory | implements `GameApi` |
| `src/game/GameState.ts` | `SaveData`, `SAVE_VERSION`, `defaultSave()`, `state`, `hasFlag` | |
| `src/game/SaveSystem.ts` | localStorage key `enchanted-wilds:save`, `migrate`, `save/load/newGame` | |
| `src/game/Progression.ts` | `ABILITIES`, `derivedStats`, xp curve `60*level^1.55`, shop, weapon upgrades | |
| `src/world/Physics.ts` | 2 m cached heightfield, colliders, `groundHeight`, `resolve`, `raycast`, `lineOfSight` | |
| `src/world/Terrain.ts` | analytic `terrainHeight`, `regionAt`, `waterLevel`, `ZONES` (flattened pads), `CORRIDORS`, `RIDGES` | |
| `src/world/TerrainMesh.ts` | 12x12 chunked terrain + `onBeforeCompile` splat (dirt/cobble/flagstone) | |
| `src/world/Environment.ts` | sky dome, per-region mood table (colours, fog, sun, exposure), mood blending | |
| `src/world/World.ts`, `Interactables.ts` | builds NPC/chest/switch/door/pickup entities from `WorldData`; location discovery + checkpoints | |
| `src/world/regions/*.ts` | scenery per region; `common.ts` has Builder/Scatter/StaticBatch/Culler/sample/okSolid; `layout.ts` blockers + paths | |
| `src/world/props/*.ts` | structures and interactive prop geometry | |
| `src/player/Player.ts` | movement, combo, heavy, dodge, abilities, status effects | |
| `src/player/CameraRig.ts` | orbit camera, obstruction ray, lock-on, shake | |
| `src/combat/Combat.ts` | target registry, `queryArc/queryRadius/nearestTarget`, `hitPlayerSphere`, pooled projectiles | |
| `src/enemies/*` | `EnemyManager`, `Enemy` state machine, `Boss` generator scripts, `Hazards`, `EnemyConfig` data, models | |
| `src/quests/*` | `QuestDB`, `QuestSystem`, `Dialogue` (code-built nodes) | |
| `src/items/ItemDB.ts` | `ITEMS`, `SHOP_STOCK`, `WEAPON_UPGRADES` | |
| `src/ui/*` | `UI` mounts `Hud`, `DialogueBox`, `Panels`, `Screens` into `#ui-root`; `icons.ts` SVG; `dev/harness.html` standalone UI test | |
| `src/audio/*` | `AudioManager` (buses, voice cap), `sfx.ts`, `music.ts`, `ambience.ts` | |
| `src/vfx/VfxApi.ts`, `Vfx.ts` | interface + pooled particle implementation | |
| `src/assets/models/*`, `src/assets/generated/*` | hand-refined factories and img2threejs blockouts | |
| `assets-src/<id>/`, `scripts/assets/` | reference + `object-sculpt-spec.json`; generator scripts | |

## Handy numbers

- Player: radius 0.45, height 1.8, walk 6.2, sprint 9.6, jump 9.2, gravity 26, dodge 15 m/s for 0.42 s, 0.75 s cooldown, i-frames 0.34 s.
- Start HP/MP 100/50; per level +12 HP, +6 MP; start coins 25; autosave 45 s.
- Enemy sleep distance 120 m, hide 180 m, at most 2 melee attackers at once (`attackSlots`).
- Quality tiers `low | medium | high` (`Settings.ts`): DPR cap 1/1.5/2, shadows off on low, shadow map 2048 (4096 high), scenery density 0.4/0.75/1.
