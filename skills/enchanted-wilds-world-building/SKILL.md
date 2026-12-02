---
name: enchanted-wilds-world-building
description: Building and extending the world of The Enchanted Wilds - regions, WorldData placement (NPCs, chests, switches, doors, spawns, pickups, locations), corridors and gates, flattened zones, colliders and platforms, blocker-based clearances, foliage instancing and seeded procedural scatter, plus level-design checks (reachability, soft-lock, pacing). Use when adding or moving anything in the world, building a region or a prop, changing terrain/paths/gates, scattering vegetation, or checking that content is reachable and not blocked by scenery.
---

# World building (Enchanted Wilds)

World = analytic terrain + data-driven content + per-region scenery builders. Gameplay content is declared in `src/world/WorldData.ts`
(single source of truth for quests, map, spawns); scenery builders read it and keep clear of it.

## Layers (bottom to top)

1. `src/world/Terrain.ts`: pure functions `terrainHeight`, `regionAt`, `waterLevel`, `isWalkable`, `playableMask`. Shapes: irregular region blobs, `CORRIDORS`
   (walkable bridges between regions, width 14-16), flattened `ZONES` (village, arenas, camps, castle plateau h=16), `RIDGES` (rock walls that seal valley/swamp
   arenas except the door gap), `POCKETS` + `EXTRA_TRAILS` (playable pockets reaching hidden spots). Gameplay, rendering and the map all use the same functions.
2. `src/world/Physics.ts`: caches heights on a 2 m grid, static circle/box colliders with vertical extents (stand on top, step 0.6 m), `raycast` for camera, `lineOfSight`.
3. `src/world/regions/<region>.ts` builders (`buildForest`, `buildPlains`, `buildValley`, `buildSwamp`, `buildCastle`) called from `regions/index.ts` inside try/catch (a failing
   region logs and the game still starts: check the console after changes). Shared tools in `regions/common.ts`, vegetation/rock/crystal geometry in `regions/foliage.ts`,
   structures in `src/world/props/structures.ts`, water in `regions/water.ts`, paths/streams/blockers in `regions/layout.ts`.
4. `src/world/World.ts` + `Interactables.ts`: build entities from `NPCS`, `CHESTS`, `SWITCHES`, `DOORS`, `PICKUPS`; discover `LOCATIONS` (sets `loc_<id>`, checkpoints).
5. `src/enemies/EnemyManager.ts`: `SPAWNS`, `BOSSES`.

## Placement rules (all data in `WorldData.ts`, positions are world [x, z]; y comes from terrain)

| Thing | Clearance enforced by `registerWorldBlockers()` | Also check |
|---|---|---|
| NPC | scatter blocked within 3 m | a flat zone (`ZONES`) so they do not float/sink; face `yaw` toward the path |
| Chest | 3 m | reachable (path or open ground); `requiresFlag` for gated ones; tier wood/iron/royal matches reward value |
| Switch | 3.5 m | visible from where the previous puzzle step ends; `requiresFlag` when ordering matters |
| Pickup | 1.8 m | not inside water/collider; counts >= quest need + 1 spare (glowcaps 7 for 5, shards 6 for 6 -> make sure drops cover) |
| Door/gate | `width/2 + 2.5` | corridor width >= gate width + 2; `openFlag` set by a quest step/boss; `lockedHint` explains the unlock |
| Boss arena | `arenaRadius + 1` | flat zone radius >= arenaRadius + 4, one entry, no props inside the circle, `requiresFlag` consistent |
| Spawn group | `radius + 2.5` | `walkable`, not on a path crossing the first 20 m of a region start, not within 12 m of an NPC or checkpoint |
| Location | none | `radius` covers the landmark; `checkpoint: true` only on safe ground outside arenas |

Never place solid scenery (trees, rocks, buildings) without `okSolid(x, z, margin)` or the `sample(..., { solid: true })` option: it already excludes paths, corridors,
gates and blockers. Add `addBlocker(x, z, r)` for each hand-placed clearing in the builder (see the clearings at the top of `buildForest`).

Collider rotation: `Physics.addBox(..., rot, ...)` uses the **opposite sign** of `Object3D.rotation.y`. Pass
`-mesh.rotation.y` (as `regions/common.ts` and `Interactables.ts` do), or rotated walls, chests and doors block the wrong area.
`Player.teleport(x, z)` lands on the terrain (or a low platform), never on top of walls or roofs.

## Add or change content (procedures)

**New landmark/prop**: write a geometry factory in `src/world/props/structures.ts` using `Builder` (vertex colours, merged) and `cached(key, make)`; place it with `StaticBatch.add/addGround`
(merged per 70-80 m cell) or `Scatter` (instanced); add a collider (`trunkCollider` / `boxCollider`, `blocksCamera:true` for tall things); register a blocker; add the `glows`/flames
list for lights. One draw call per cell and material, not per prop.

**New region**: `REGIONS` + `RegionId` (`src/core/types.ts`); `ZONES`/`CORRIDORS`/`playableMask` in `Terrain.ts`; `MOODS` in `Environment.ts`; builder file + entry in `regions/index.ts`;
`LOCATIONS`, `DOORS`, `SPAWNS`, `NPCS`, `CHESTS` in WorldData; map art `src/ui/mapart.ts`; audio mood (`enchanted-wilds-audio`). Check the corridor from the neighbouring region is walkable end to end.

**New gate**: `DoorDef` with `openFlag`; make a quest step set that flag via `stepFlags` (or a boss/switch); add the corridor `CORRIDORS` segment and a `PATHS` entry; the door collider
is removed when the flag is set (`DoorEntity`): verify by walking through it after setting the flag.

**Platforms/ledges**: colliders have `minY/maxY`; the player auto-steps up to 0.6 m and lands on `maxY`. For a jumpable ledge keep rise <= 1.4 m (jump apex 1.63 m).
Stairs: risers <= 0.5 m. A collider top you cannot climb must not look climbable.

## Scatter and procedural placement

- Always use the seeded RNG: `ctx.rand` (from `mulberry32(1337)` in `World.build`) or `mulberry32(hash(id))`. No `Math.random()` in builders, so the world is identical every run and screenshots compare.
- Give each decoration layer its own derived stream if you add layers (`mulberry32(seed ^ layerId)`), otherwise adding one roll reshuffles everything after it.
- `sample(ctx, cx, cz, radius, spacing, fn, opts)`: jittered grid, density by quality (x0.4/0.75/1); `opts.region/path/solid/noWater/minMask/stream` filters.
  Use `fbm(x*k, z*k)` thresholds for forest density/clearings, `rimSample` for region edges.
- Instancing: `Scatter` per spatial cell (`cell`, `maxDist`) + `Culler` (0.2 s tick). Merge static props with `StaticBatch`. Budget: whole world < 300 draw calls on medium.
- Connectivity check (do it for every new area): flood-fill or walk the corridor grid from the region spawn using `Physics.walkable` + colliders; reject if a quest target cell is unreachable.

## Level design checks

- **Metrics**: player radius 0.45, height 1.8, jump apex 1.63 m, dodge 6.3 m, sprint 9.6 m/s. Corridors >= 6 m wide for fights; arenas 22-24 m radius.
- **Pacing per region**: rest (hub) -> small fight -> landmark/reward -> mini-challenge (pillars/beacons) -> boss; a checkpoint before every boss and after every gate.
- **Gating**: key/ability gates are flags (`gate_*`, `switch_*`, `boss_*`); revisit rewards (secret chest behind `barrier_forest_broken`) are optional, never required.
- **Soft-lock review**: list every flag-set path; confirm the player can never end up on the wrong side of a closed gate, in water they cannot leave, or inside a collider (respawn at
  `state.data.checkpoint` must be outside arenas and on walkable ground).
- **Guidance**: paths (`PATHS`) lead to each POI; landmarks visible from decision points; light/colour marks the objective.

## Verify by

- Console shows no `[regions] <name> failed`; `renderer.info.render.calls` within budget (see performance skill).
- Teleport (`__game.player.teleport(x,z)`) to each new POI and screenshot; walk from the corridor to it with scripted input and assert arrival (`player.position` within radius).
- `__game.world.physics.walkable(x,z)` true at every NPC/chest/switch/pickup/spawn position; `okSolid` false at each of them (nothing solid placed on top).
- Gate: before flag, `physics.resolve` blocks movement across the door line; after `__debug.setFlag(openFlag)`, the player passes.

References: `references/placement-checklist.md` (validation script outline, pocket/ridge rules, seeded scatter recipes).
