# AI patterns beyond the base state machine

The project deliberately uses one FSM per enemy plus generator scripts for bosses. Promote to something heavier only when a state's
transitions stop fitting on one screen.

## Which model

| Situation | Use |
|---|---|
| 2-6 states with obvious exits (goblin, wolf, mushroom) | the existing FSM in `Enemy.ts`; override `chase()` for behaviour |
| Boss with 5-8 ordered attacks, phases | generator script (`yield seconds`) in `bosses.ts`: readable, debuggable, no graph |
| Many interchangeable behaviours scored by context (pack roles, target choice) | utility scoring inside `chase()`: score each candidate 0..1 and pick the max |
| Multi-step plans | do not use GOAP here |

## Utility scoring snippet (for a new pack behaviour)

```ts
// inside a subclass chase(): decide between circling, lunging, retreating
const scores = {
  lunge: this.slotFree() * clamp01(1 - Math.abs(dist - 5) / 3) * (this.cds[0] <= this.t ? 1 : 0),
  circle: 0.4 + 0.3 * clamp01(dist / 10),
  retreat: this.hp < this.maxHp * 0.25 ? 0.8 : 0,
};
// hysteresis: keep the last choice unless another beats it by 0.15 (avoids flicker)
```
Normalise all considerations to 0..1; a factor of 0 vetoes. Add a small bonus (0.1-0.2) to the current choice only if its raw score is > 0.
Choose the best, not random, unless you want variety: then softmax with temperature >= 0.1 and subtract the max score first.

## Perception (keep cheap)

Current enemies use distance only (`aggro`) plus alert sharing. If you add sight: check squared distance, then the view cone
(`dot(forward, dir) > cos(halfAngle)`), then at most one `physics.lineOfSight(a, b)` (terrain + camera-blocking colliders) every 0.1-0.2 s per enemy,
staggered by `index`. Chase the last known position for ~3 s after sight is lost instead of reading the live position.

## Anti-flicker and anti-cheese

- Separate enter/exit thresholds: chase at `aggro`, give up at `aggro*2.1` (already), minimum time in a state (`notice` 0.5 s).
- Spawn camping: enemies heal while returning; leash stops cheese from the other side of a ridge.
- Safe-spot exploits: a spot where an enemy cannot reach but the player can hit (unwalkable pocket, water edge). Ranged enemies must be able to hit anywhere
  melee can; melee must be able to path to anywhere the player can stand. Test by standing on every prop/platform in the arena.
- Projectile kiting: ranged enemies keep `minRange` 3-5 and move (kite) so they cannot be pinned in a corner forever; add a charge/dash option if the player stays far.
- Flying enemies (`flying`, `hover`) ignore terrain but still need a dive/return cycle; they must land hits, not hover forever.

## Debugging recipes

- Log transitions: wrap `setState` to push `[time, id, state]`; more than 2 transitions per second per enemy = missing hysteresis.
- Draw state above the head in dev: set `cfg.name` + state into the existing health-bar sprite or add a tiny canvas label only under `import.meta.env.DEV`.
- Stuck test: spawn 6 enemies in each region, hold the player still for 20 s, assert each moved >= 0.5 m toward the player in the first 5 s (or returned home).
- Allocation test: record `performance.memory.usedJSHeapSize` over 60 s of a full fight; a sawtooth bigger than a few MB means per-frame allocations.

## Boss script tips

- One attack = one generator. `yield* this.approach(range, maxT)` first so attacks start at the right distance.
- Telegraph with `this.ctx.vfx.telegraph(pos, r, dur, color)` then `yield dur`; apply damage with `this.blast(...)` or `hitPlayerSphere` after the yield.
- Keep each telegraph's `dur` >= `this.W(t, 0.5)` so enrage never drops below half a second.
- Use `invuln = true` only for phase transitions and the intro; never for normal attacks (the player must be able to punish recovery).
- Summons: spawn with `this.summon(type, n, minR, maxR)`, gate re-summon on `liveSummons() === 0` and a cooldown.
