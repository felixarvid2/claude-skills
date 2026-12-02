# Effect recipes (starting parameters)

Values are starting points taken from the current code; change them in the owning file and re-judge with screenshots.

## Hit / kill

```ts
// light hit (Player.dealDamage): spark at target chest height
vfx.hitSpark(hp, crit ? '#ffd84d' : '#fff4c2', crit);
// kill (Enemy.die): death burst + big spark in the enemy's deathColor
vfx.burst(c, { color: cfg.deathColor, count: 22, speed: 4.5, size: 0.4, life: 0.7, up: 0.4 });
vfx.hitSpark(c, cfg.deathColor, true);
```

Death styles (`EnemyConfig.deathStyle`): fall, pop, shatter, crumble, sink, dissolve. Each has its own colour (`deathColor`) and
anim in `src/enemies/Enemy.ts`; a new enemy picks the style that matches its material (crystal = shatter, stone = crumble, fungus = pop).

## Player abilities

```ts
// Crystal Nova (Player.tryAbility 'nova')
vfx.ring(pos, { color: '#c79bff', radius: 9, duration: 0.6 });
vfx.burst(chest, { color: '#c79bff', count: 60, speed: 12, size: 0.45, life: 0.7, gravity: 2 });
cam.shake(0.5);          // then queryRadius(pos, 9) -> damage + freeze(2.5)
// Heavy smash release
vfx.ring(center, { color: lvl >= 1 ? '#ffd84d' : '#9fd3ff', radius: 2.5 + lvl*1.5, duration: 0.45 });
vfx.burst(center, { color: '#e8d6a8', count: 20, speed: 6, size: 0.45, life: 0.6, gravity: 8, up: 0.8 });
// Charge feedback (every frame while holding, probabilistic)
if (Math.random() < dt*20) vfx.trail(pos, charge >= 1 ? '#ffd84d' : '#9fd3ff', 0.3);
```

## New effect templates

**Falling strike (meteor/anvil style, fantasy: boulder or crystal spear)**
anticipation 0.2 s shadow circle (`telegraph` small) -> telegraph 0.8 s growing disc -> impact (ring + 30 debris `burst` gravity 10 + shake 0.6 + hit-stop only if the player
landed it) -> payload none -> aftermath `cloud` dust 1 s. Implement with `Hazards.groundStrike(x,z,r,delay,dmg,color,source,spikeColor,knock,fn)`.

**Line/lane attack (charge or beam of light)**
Telegraph = row of 4-6 small `telegraph` discs along the lane filling in sequence (0.1 s apart) so the lane reads without a new mesh;
payload = `trail` samples along the path each frame; damage test = `hitPlayerSphere` per segment.

**Orbiting satellites (shield of leaves/crystals)**
One `InstancedMesh` created at spawn (<= 12 instances), animated from effect time; disposed with the owner. Pulse emissive via `onBeforeCompile` uniform
shared with `timeU` (see `enchanted-wilds-shaders`).

**Vine/root burst (Thornmaw roots)**
Sequence of `groundStrike` calls spaced by a fixed gap toward the player (use the boss generator script: `yield 0.12` between calls),
spike colour `#5a3a22`, telegraph colour `#9bff6a`.

**Weapon trail upgrade**
Keep `slashArc` as the base; add `reachAdd` rings for 3rd combo hits; the trail colour comes from the module function `weaponTrailColor(id)` at the bottom of `src/player/Player.ts`. Do not add per-weapon particle systems.

## Boss arena language

`src/enemies/Boss.ts` draws an additive cylinder wall + ring at the arena radius (colour `stats.arenaColor`, fade-in 1.5 s after the intro).
It marks the fight and hides nothing: keep wall opacity <= 0.35. Phase change = `onPhase()` generator: roar anim, `ring` radius 12 in the
enrage colour, 40-particle burst, `cam.shake(0.8)`, `yield 1.1` so the player gets a breath.

## Reduced-motion fallback (suggested)

Add a `Settings.reduceMotion` flag; when on: shake x0.3, no full-ring flashes above 3/s, longer telegraph fills, hit-stop 0. Read it in
`CameraRig.shake`, `Game.hitStopTimer` assignment, and `Vfx.ring`.

## Perf notes

- `Vfx.update` loops all 3000 slots every frame; keep `MAX_PARTICLES` and consider an active-count early-out if profiling shows it.
- Additive overdraw is the GPU cost on SwiftShader and low-end laptops: cap particle size and count before reducing life.
