---
name: enchanted-wilds-combat-vfx
description: Spell, slash, impact, projectile and boss-telegraph visual effects for The Enchanted Wilds through the pooled VfxApi (src/vfx/VfxApi.ts, Vfx.ts), Combat projectiles and enemy Hazards. Covers the 5-beat choreography (anticipation, telegraph, impact, payload, aftermath), distinct silhouettes per effect, pooling and allocation rules, colour/readability rules and budgets. Use when adding or changing a spell, weapon trail, hit effect, enemy attack telegraph, boss attack, or any combat particle effect.
---

# Combat VFX (Enchanted Wilds)

All gameplay code talks to the `VfxApi` interface (`src/vfx/VfxApi.ts`); `src/vfx/Vfx.ts` implements it with a pooled particle
system. Never `new THREE.Mesh` inside gameplay for an effect that can fire more than once.

## The API today

| Call | What it is | Used by |
|---|---|---|
| `burst(pos, {color,count,speed,size,life,gravity,up,additive})` | spherical particle burst | everything |
| `hitSpark(pos, color, big)` | 14 (28 big) sparks + short white flash puffs | melee hits, projectile impacts, deaths |
| `slashArc(origin, yaw, {color,radius,arc,duration,tilt,reverse})` | 22x3 particle crescent in front of `yaw` (0 = +Z) | combo swings, whirlwind (arc 2*PI) |
| `ring(pos, {color,radius,duration})` | pooled expanding additive ground ring | heavy smash, nova, boss start, level up |
| `telegraph(pos, radius, duration, color='#ff3b3b')` -> `{cancel()}` | ring + filling disc decal, pooled | enemy windups, `Hazards.groundStrike` |
| `trail`, `sparkle`, `levelUp`, `heal`, `cloud` | continuous/ambient helpers | charge, pickups, poison/spore |
| `update(dt, camera)` | advances the 3000-particle ring buffer and pooled rings | `Game.frame` |

Particle store: `MAX_PARTICLES = 3000` typed arrays in `Vfx.ts`; a cursor overwrites the oldest particle, so overload degrades
gracefully instead of allocating. Rings and telegraphs grow their pools on demand and are reused.

Player projectiles and enemy shots: `Combat.spawnProjectile(spec)` (`src/combat/Combat.ts`, pooled, homing, gravity, splash,
`onImpact`). Delayed/lingering enemy hazards: `src/enemies/Hazards.ts` (`poisonZone`, `ring` = jumpable shockwave, `groundStrike` =
telegraph + delayed hit + rising spike).

## 5-beat choreography (apply to every signature effect)

| Beat | Share | In this game |
|---|---|---|
| 1 Anticipation | 15-25 % | windup pose, `vfx.trail` motes pulled to the hand/weapon, charge colour change (blue -> gold at full heavy charge) |
| 2 Telegraph | 10-20 % (enemies) | `vfx.telegraph` on the ground at the exact hit area; same warning colour for all enemy attacks |
| 3 Impact | 5-12 % | brief hold (hit-stop 0.035-0.08 s), `hitSpark` (big on crit/kill), `ring`, `cam.shake`, sound on the same frame |
| 4 Payload | 30-45 % | the readable body: arc, orb, nova ring, pool, spike; lasts as long as it can hurt |
| 5 Aftermath | 15-25 % | fading ring, drifting `cloud`/embers, scorch-like pool; never pop out instantly |

Impacts snap open fast (30-70 ms) and decay longer (0.3-0.8 s); do not use symmetric fades. Pair hit-stop with the spark so the freeze
frames the peak (see `enchanted-wilds-game-feel`).

## Distinct silhouettes (no recoloured circles)

Each ability/attack gets its own shape family and palette, so players read intent from silhouette first:

| Effect | Shape | Colour |
|---|---|---|
| Arcane Bolt | homing glowing orb + particle trail (`Combat` projectile + `vfx.trail`) | `#7ab8ff` |
| Whirlwind | full 2*PI slash ring, repeating every 0.22 s | `#a0ff9a` |
| Crystal Nova | expanding ring r9 + 60 shards outward + freeze burst on victims | `#c79bff` |
| Healing Bloom | rising motes + soft ring over 6 s | `#ff9ad5` / `#7dff9a` |
| Weapon slash | crescent sized to reach, `reverse` alternates direction, weapon-coloured (`weaponTrailColor`) | per weapon |
| Enemy melee | ground telegraph at `reach`, radius `radius` | warning red |
| Boss slam/shockwave | filling disc then jumpable expanding ring (`Hazards.ring`) | arena colour |
| Boss spikes/roots | `Hazards.groundStrike` with rising spike mesh | per boss |
| Poison/spore | `cloud` + `poisonZone` disc, green/violet | `#69d84a`, `#e8a0ff` |

When adding an effect pick a family not yet used by a sibling ability (cone/fan, line/lane, ring, orbiting satellites, falling
strike, vine/tendril, wave). Fantasy only: runes, crystals, leaves, embers, motes; no scanlines/hologram/glitch looks.

## Readability rules

1. Hazards = warm red/orange or the boss arena colour; loot/pickups = gold/white sparkle; heals = green/pink; player magic = cool blue/violet/green.
2. The telegraph shows the **real** hit area (same radius as the damage test) and fills over the real windup duration.
3. Particles must not cover the player's body/feet or the next enemy telegraph: additive, small (0.25-0.6 m), life <= 0.7 s for bursts.
4. At most one full-screen-ish effect at a time; nova ring and boss rings can overlap only with different colours.
5. No effect depends on bloom (there is no post-processing); contrast comes from additive colour on dark/mid values.

## Adding an effect (procedure)

1. Define the event: `bus` event or `VfxApi` method name; add to `VfxApi.ts` with a one-line doc.
2. Implement in `Vfx.ts` using the existing pools. Reuse module-level scratch vectors; the current `slashArc`, `sparkle`, `levelUp`,
   `heal`, `cloud` allocate a `new THREE.Vector3()` per call (acceptable for rare events, not for per-frame): fix when you touch them.
3. Call it from the owner (Player/Enemy/Boss/Hazards) at the right beat; never from `update` every frame without a gap.
4. Add sound via the matching bus event (`enchanted-wilds-audio`) and shake/hit-stop per tier.
5. If it needs a new additive mesh: create once at construction, `visible=false`, `depthWrite=false`, share geometry, dispose in the owner's `dispose()`.

## Budgets (SwiftShader and mid laptops)

Peak combat target: <= 3000 live particles (hard cap), <= 10 simultaneous rings/telegraphs, 0 dynamic lights for VFX (the project
has no VFX point lights; fake glow with additive sprites/rings), no new post passes. Check `renderer.info.render.calls` before/after
a boss fight: effects must add < 15 draw calls.

## Verify by

- Fire the effect 50 times in a loop (`__game.vfx.burst(...)`); `renderer.info.memory.geometries/textures` and heap do not grow.
- Screenshot at anticipation, impact, +0.3 s, +1 s: all five beats visible, telegraph matches the hit area (`enchanted-wilds-qa-release`).
- Boss fight at 'low' quality: still readable, still no console errors.

References: `references/effect-recipes.md` (parameter sets for current effects and new-effect templates).
