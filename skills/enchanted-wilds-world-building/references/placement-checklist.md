# Placement checklist and validation recipes

## 1. Data validation in the browser console (dev build)

Paste in Playwright `page.evaluate` or the console after `window.__game` exists. It uses only real exports reachable from `__game`
(`world.physics`) and the data you import in a Vite dev page. For repeatable checks, add a tiny dev-only module that imports the tables and
exposes `window.__checks` under `import.meta.env.DEV`.

```ts
import { NPCS, CHESTS, SWITCHES, PICKUPS, SPAWNS, DOORS, BOSSES, LOCATIONS } from './world/WorldData';
import { regionAt, isWalkable } from './world/Terrain';
export function checkWorld(phys: { walkable(x: number, z: number): boolean }): string[] {
  const bad: string[] = [];
  const all: [string, string, [number, number], string?][] = [
    ...NPCS.map((n) => ['npc', n.id, n.pos, n.region] as [string, string, [number, number], string]),
    ...CHESTS.map((c) => ['chest', c.id, c.pos, c.region] as [string, string, [number, number], string]),
    ...SWITCHES.map((s) => ['switch', s.id, s.pos, s.region] as [string, string, [number, number], string]),
    ...PICKUPS.map((p) => ['pickup', p.id, p.pos, p.region] as [string, string, [number, number], string]),
    ...SPAWNS.map((s) => ['spawn', s.id, s.pos, s.region] as [string, string, [number, number], string]),
    ...BOSSES.map((b) => ['boss', b.id, b.arena, b.region] as [string, string, [number, number], string]),
    ...LOCATIONS.map((l) => ['loc', l.id, l.pos, l.region] as [string, string, [number, number], string]),
  ];
  for (const [kind, id, [x, z], region] of all) {
    if (!phys.walkable(x, z)) bad.push(`${kind} ${id} not walkable at ${x},${z}`);
    if (region && regionAt(x, z) !== region) bad.push(`${kind} ${id} declared ${region} but terrain says ${regionAt(x, z)}`);
  }
  void DOORS; void isWalkable;
  return bad;
}
```
Expect a few legitimate mismatches near region borders (corridors): decide per case whether to move the object or fix `region`.

## 2. Quest reachability audit

For every `QuestDef` step in `src/quests/QuestDB.ts`:
- `talk/deliver`: NPC id exists in `NPCS`; the NPC is reachable at that point of the progression.
- `kill`: a `SPAWNS` group of that type exists in the stated region and has `count` >= objective count (or there is a respawn via `resetAll`): the totals must cover it
  even after earlier steps killed some.
- `collect`: `PICKUPS` + chest/enemy drops provide at least `count` (+1 spare).
- `switch`: all ids exist in `SWITCHES`; `requiresFlag` chain has no cycle.
- `boss`: `BOSSES` entry, its `requiresFlag` is set by an earlier step.
- `reach`/`region`: `LOCATIONS` entry; the region is enterable (gate flag set earlier).
- `flag`: some code path actually calls `setFlag` for it.
Output a table and fix every row marked unreachable before shipping.

## 3. Seeded scatter recipes

```ts
// Scatter clumps (flowers, mushrooms) around anchors without touching paths
sample(ctx, cx, cz, radius, 3.2, (x, z, h, rnd) => {
  if (fbm(x * 0.05, z * 0.05, 2) < 0.1 + rnd() * 0.2) return;          // patchy density
  flowers.add(x, h, z, rnd() * TAU, rr(rnd, 0.8, 1.3), 1, 1, pick(rnd, palette));
}, { region: inForest, path: 1.0, noWater: true });
// Ring of stones around a shrine (deterministic)
for (let i = 0; i < 9; i++) { const a = (i / 9) * TAU + rand() * 0.2; stone(x + Math.cos(a) * 6, z + Math.sin(a) * 6, rand()); }
```
Use `hash2(x, z)` for per-point variation that must be stable even if call order changes (e.g. tint by position).

## 4. Collider hygiene

- Circle colliders for trunks/pillars (r = visual radius * 0.8), boxes (half extents) for walls/buildings; one collider per solid, never per mesh part.
- `minY` below the ground (y - 1) so slopes do not leave gaps; `maxY` = top for standing; `blocksCamera` true for tall solids so the camera rig can pull in.
- Remove gate colliders with `removeByTag(tag)` when opened; tag every collider you may need to remove.
- Keep collider counts low near the player: the broad-phase is a 16 m grid (`CELL`); thousands of trunks are fine, tens of thousands are not.

## 5. Ridges, pockets, arenas

Arena pockets (`POCKETS`) are small playable circles beyond ridges; they must be flat (ZONES h) and connect to the door gap via `EXTRA_TRAILS`.
The ridge (`RIDGES`: x, gapZ, gapHalf) leaves only the door gap: when changing a door position, move the ridge gap and the trail with it, then walk through.
