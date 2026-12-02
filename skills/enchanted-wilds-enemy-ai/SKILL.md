---
name: enchanted-wilds-enemy-ai
description: Enemy and boss design for The Enchanted Wilds - data-driven archetypes (EnemyConfig/AttackDef), the Enemy state machine (idle, notice, chase, windup, active, recover, hurt, return), telegraphed attacks with no contact damage, attack slots, aggro/leash/sleep rules, freeze/stagger/poise, spawns and resets, and generator-scripted bosses with phases and arenas. Use when adding or tuning an enemy type, an attack, a boss phase, a spawn group, or when enemies get stuck, cheat, chain-stun the player, or never reset.
---

# Enemy and boss AI (Enchanted Wilds)

Rule from the brief: **no enemy simply walks into the player and deals contact damage.** Every damage event is a telegraphed attack hit-test during
an `active` window. Enemies are mostly data; code subclasses only add movement/behaviour quirks.

## Architecture

| File | Contents |
|---|---|
| `src/enemies/EnemyConfig.ts` | `ENEMY_CONFIGS: Record<EnemyType, EnemyConfig>` (hp, speed, aggro, leash, xp, radius, height, behaviour, `attacks: AttackDef[]`, `poise`, `deathStyle`, colours) and the `AttackDef` shape |
| `src/enemies/Enemy.ts` | base class: state machine, damage/stagger/freeze/death, wander/chase/strafe helpers, telegraph creation (`lockAttack`), attack effects by `kind` (`beginActive`) |
| `src/enemies/archetypes.ts` | per-type subclasses (Goblin club/spear, Mushroom hop/split, Wolf flank/lunge, Sprite kite/shots, Guardian slow slam, Dragonfly dive, Lurker submerge/spit/stomp, Knight combo/thrust) and `createEnemy` + `CLASSES` map |
| `src/enemies/models/*.ts` | procedural rigs (`makeRig` in `shared.ts`: `root`, `parts`, `poses` table, `apply`) |
| `src/enemies/Boss.ts`, `bosses.ts` | `Boss extends Enemy`: generator-scripted attacks, phase thresholds, arena wall, containment, summons, enrage |
| `src/enemies/Hazards.ts` | pooled `poisonZone`, `ring` (jumpable shockwave), `groundStrike` (telegraph + delay + spike) |
| `src/enemies/EnemyManager.ts` | spawns from `SPAWNS`/`BOSSES`, wake/sleep/hide by distance, attack-slot census, `activeBoss`, `inCombat`, `resetAll()` |

## State machine

`idle` (wander within ~5 m of spawn) -> player within `cfg.aggro` -> `notice` (0.5 s "!" + allies in the same `group` within 16 m alerted) ->
`chase` (move to `preferredDist`, else strafe; `tryAttack`) -> `windup` (face player for the first 35 %, then **lock** aim and place telegraph) ->
`active` (hit test / projectile / dash) -> `recover` -> `chase`. `hurt` interrupts when `canStagger`. Give-up: `dist > aggro*2.1` or `> leash` from spawn
-> `return` (walks home, heals 10 %/s, re-notices at 0.55 aggro). `dead` plays `deathStyle`, emits `enemy:killed` once, unregisters from `Combat`.

Fairness rules already encoded (keep them):
- `attackSlots`: at most 2 non-ranged enemies in `windup/active` at once; others circle (`strafe`). `lungeLock` prevents simultaneous dashes.
- Attack choice: weighted random among attacks that are off cooldown and in `[minRange, maxRange]`; cooldown = `cooldown + windup + active + recover`.
- Chain attacks (`chain`, `chainChance`) only follow a completed attack; their windup is shorter (0.38-0.4) but still >= 0.38 s.
- Stagger: `poise` lists `DamageSource`s that never stagger (guardian: melee/spell/whirlwind/sunfire); attacking enemies resist light hits (only `heavy`/`nova`
  break an attack, never on guardians); `hurtImmune` 0.9 s after a stagger stops stun-lock; knockback is x0.25 when poised.
- `freeze(seconds)` (Crystal Nova): cancels telegraphs, switches `windup/active` to `chase`, blocks movement and attacks. Bosses ignore freeze (small burst only) and stagger.
- `Damageable` contract (`src/core/types.ts`): `id`, `position`, `radius`, `height`, `alive`, `takeDamage(amount, knockback, source)`. Registered in `Combat` on spawn.

## AttackDef kinds

`melee` (arc/sphere in front at `reach`, `radius`), `aoe` (on self), `dash` (lunge along the locked direction at `dashSpeed`), `shot` and `spit`
(projectiles via `Combat.spawnProjectile`, `proj` params, `spit` has gravity + splash), `spore`, `stomp`, `slam` (ground AoE + jumpable shockwave `Hazards.ring`).
Telegraph (`tele` > 0) is auto-placed by `lockAttack`: melee/slam in front at `reach`, dash at the player's locked position, others on self; colour warning
red/orange, green for spore/stomp.

## Add an enemy type (checklist)

1. `EnemyType` union in `src/world/WorldData.ts` (quests and spawns reference it). TypeScript will then force a `ENEMY_CONFIGS` entry.
2. `EnemyConfig.ts`: stats + `attacks` using the `A({...})` helper. Choose `behavior` (`melee | ranged | flank | hop | kite | slow | dragonfly | lurker | knight`).
   Stats guideline: trash 30-50 hp / 7-13 dmg, elite 80-170 hp / 12-24 dmg, windup >= 0.6 s for openers.
3. Model: `src/enemies/models/<name>.ts` exporting `createXxxModel(): Rig` (origin at feet, forward +Z, pose table keyed by `windPose/strikePose` names used in the config) and
   register in `makeRig` in `archetypes.ts`. Distinct silhouette and palette from siblings; no sci-fi.
4. Class: subclass `Enemy` (only override `chase`, `isRangedAttacker`, `attackAllowed`, `onNotice`, `beginActive`... when behaviour differs) and add it to `CLASSES`.
5. Place: `SPAWNS` entries (group id, count, radius, optional `activeFlag`). Positions must be walkable (`Physics.walkable`) and outside gates/NPC/chest blockers
   (`enchanted-wilds-world-building`). Spawns use a seeded RNG from the group id, so layouts are deterministic.
6. Rewards: `xp` in config, material drops in `Game.wireEvents` drop map, quest `kill` objectives optional.
7. Audio/VFX: death colour + style, `hitColor`; sounds come from the `enemy:damaged/killed` events automatically.
8. Verify (below).

## Bosses

`Boss` subclasses implement `pickAttack(): Generator<number>` (each `yield t` waits t seconds; attacks are readable scripts: approach -> pose -> telegraph ->
blast) and `onPhase(phase)` (invulnerable transition: roar, ring, summon). Stats: `hp, speed, radius, height, thresholds[]` (hp fractions),
`arenaColor`. Current: Thornmaw 600 hp (50 %), Colossus 1100 (60/30 %), Morwen 1500 (50 %), Malgrath 2400 (66/33 %).

Rules: the fight starts when the player enters `arenaRadius` (`boss:started`); `containPlayer` keeps the player inside the arena; `pick()` never repeats the last attack;
`W(t, min)` scales windup by `tm` but never below `min` (0.5) so enrage cannot become unreadable; phase 2 changes attack mix and speed (`speedMul`, `tm 0.8`),
not just numbers; summons are limited (`liveSummons()`), give 0 xp, and are cleared on death; death = long dramatic sequence then `boss:defeated` ->
`Game.wireEvents` sets `defeatedFlag`, rewards, saves. A boss requires its `requiresFlag` (Thornmaw needs `forest_shrine_lit`). Dying resets the fight (`resetAll`).

## Performance and lifecycle

- Enemies > 120 m from the player sleep (no AI/animation), > 180 m are hidden; keep per-enemy `update` allocation-free (module scratch vectors `_v/_w`).
- Bosses within 170 m or fighting update. Telegraph handles must be cancelled in `cancelTeles()` on stagger/freeze/death (leaks leave floating red discs).
- Enemies do not respawn during play: only `resetAll()` (new game, continue, respawn after death) rebuilds them. Do not add timers that respawn silently.
- Pathing is direct steering with terrain/collider resolution (no navmesh). Keep arenas open; add obstacles only with room to walk around (>= 3 m gaps).
  If agents get stuck: check `Physics.resolve` radius vs gap, `leash` (they walk home), and that `spawn` is not inside a blocker.

## Verify by

- `__game.enemies.spawnSummon('knight', x, z, 'castle')` next to the player, then: telegraph appears before damage; damage only during `active`; rolling in the window avoids it
  (`player.invulnerable`); two enemies never attack in the same 0.3 s beyond the slot cap.
- Aggro/leash: stand at `aggro-1` m, then run 3x `aggro` away: enemy returns and heals; `state` goes `return -> idle`.
- Freeze: cast nova in range, no enemy attacks for 2.5 s; boss ignores it.
- Boss: `__debug.setFlag('forest_shrine_lit')`, teleport to the arena, deal damage via `__game.combat` targets until each threshold; assert `boss:health.phase` increments and rewards appear.
- 5 minutes idle in a region: no console errors, enemy count stable.

References: `references/ai-patterns.md` (behaviour-tree/utility notes, perception, anti-cheese, debugging).
