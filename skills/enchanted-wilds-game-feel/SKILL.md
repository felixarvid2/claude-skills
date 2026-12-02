---
name: enchanted-wilds-game-feel
description: Combat feel for The Enchanted Wilds - hit-stop, camera shake, knockback, flashes, telegraph timing (anticipation, active, recovery), readable enemy attacks, and the tuning tables with the real numbers in Game/Player/CameraRig/EnemyConfig. Use when hits feel weightless or unfair, when tuning attack timings, shake, hit-stop or knockback, when adding feedback for a new event, or when reviewing whether an enemy attack is readable and dodgeable.
---

# Game feel (Enchanted Wilds)

Feedback clarifies state; it never hides the next decision. Order of work: (1) input latency under ~100 ms, (2) response curves,
(3) contact feedback, (4) camera, (5) audio-visual sync. Fix 1 before adding juice.

## What exists (read before adding anything)

| Layer | Where | Real values |
|---|---|---|
| Hit-stop | `Player.onHitStop(seconds)` -> `Game.hitStopTimer`; while > 0 gameplay `dt = rawDt * 0.08` | light hit 0.035 s, combo 3 0.07 s, heavy 0.08 s. Timer decays in **real** time, camera/UI/audio use `rawDt` |
| Shake | `CameraRig.shake(amount)`: cap 1.2, positional amplitude `amount*0.25` m, decays `exp(-9 dt)` (about 0.25 s) | light hit 0.15, combo 3 0.35, heavy 0.4 + 0.4*charge, nova 0.5, taking damage `min(1, 0.25 + dmg/40)` |
| Knockback | `Damageable.takeDamage(amount, knockback, source)`; enemies add to `kb` (x0.9, x0.25 if `poise` lists the source) | combo 3/3/9, heavy 10 + 6*charge, nova 8, whirlwind 4 |
| Hit flash | `Enemy.flashT` 0.1 s; `CharacterModel.flash()` on the player | |
| Spark | `vfx.hitSpark(pos, color, big)`; crit = gold `#ffd84d` | 10 % crit chance, x1.5 |
| Numbers | `bus 'enemy:damaged'` -> `Hud.spawnDmg` (crit/hurt/heal variants) | |
| Audio | `AudioManager` plays `hit` (50 ms gap), `attack`, `hurt` from the same events | |

One impact = one `feedback bundle` fired from the event, not scattered calls. Prefer adding a listener to the bus (HUD, audio, VFX
already do) over new coupling in `Player.ts`.

## Tiers (use these when adding an event)

| Tier | Shake | Hit-stop | Particles | Extras | Events today |
|---|---|---|---|---|---|
| small | 0.1-0.2 | none | 0-4 | tick sound | footstep, pickup, UI |
| medium | 0.3-0.5 | 0.03-0.06 s | 6-12 | flash + spark | light/combo hits, landing > 2.5 m, enemy kill |
| large | 0.7-1.0 | 0.08-0.12 s | 20-40 | ring + number | heavy smash, nova, boss phase change, level up |

Hit-stop rules: only on hits the **player lands**, one per swing (guard with `hitThisSwing`), max ~0.12 s, never on multi-tick effects
(whirlwind ticks 0.22 s: no stop), never while the player is being hit (it would feel like input lag). Use `Math.max` merge
(`Game` already does) so overlapping hits cannot extend the freeze.

## Telegraphs: anticipation -> active -> recovery

Every `AttackDef` in `src/enemies/EnemyConfig.ts` has `windup`, `active`, `recover`, `cooldown`. The state machine in
`src/enemies/Enemy.ts` is `windup -> active -> recover`; the ground decal is `vfx.telegraph(pos, radius, duration, color)`.

Readability budget (player reaction ~0.25 s + roll 0.42 s with i-frames 0.34 s):

| Attack class | Minimum windup | Notes (real examples) |
|---|---|---|
| fast melee chain | 0.4 (follow-up) / 0.6 (opener) | goblin swing 0.6 then swing2 0.38; knight 0.65 then 0.4 |
| dash/lunge | 0.65-0.75 + lock direction at windup end | wolf lunge 0.65, dragonfly dive 0.75 with `tele` 1.4 |
| projectile | 0.8-1.1 | wisp shard 0.85, fan 1.1; speed 10-12 m/s so a roll dodges it |
| AoE slam/stomp | 1.0-1.15 + ground ring (`tele` = radius) | guardian slam 1.15, lurker stomp 1.0 |
| boss heavy | 1.2-1.6 | scripted in `src/enemies/bosses.ts`, `tm` multiplies phase-2 speed (0.8) |

Checklist for a new or changed attack:
- [ ] windup pose differs visibly from idle (silhouette change, weapon raised, colour pulse), and the telegraph colour is the shared
      warning red/orange, never used for loot or friendly effects
- [ ] total commit time (windup + active) >= roll duration so a perfectly-timed roll always has an out
- [ ] damage dealt only during `active`, as a hit test (`hitPlayerSphere`), never contact damage; `active` window 0.15-0.4 s
- [ ] a recovery of >= 0.5 s gives the player a punish window; cooldown spaces attacks, `attackSlots` caps simultaneous melee at 2
- [ ] aim locks (`locked`, `lockTarget`) at the end of windup so strafing/rolling beats the attack
- [ ] stagger rules explicit: `canStagger` ignores light hits during windup/active, heavy and nova break it (not on guardians)

## Responsiveness and cancels

- Combo input buffer: a click after 35 % of a swing queues the next swing (`comboQueued`); dodge cancels everything and grants i-frames.
  Keep this: never make the primary verb wait for an animation to finish.
- The camera must never obscure telegraphs: shake < 1.0 for anything that can repeat, no zoom during boss windups.
- `Input.endFrame` clears `pressed`; consume with `input.consume(action)` when two systems share a key (interact vs attack).

## Accessibility (not yet in `Settings.ts`: add when touching it)

Add `shakeScale` (0-1) and `reduceFlash` to `SettingsData`; multiply in `CameraRig.shake`, and replace full-white flashes by a tint.
Flashes must stay <= 3 per second.

## Tuning protocol

1. Change one number in the table's source file. 2. Reproduce with a scripted run (spawn a goblin next to the player via
`__game.enemies.spawnSummon('goblin', x, z, 'forest')`, hold attack with `__game.input.pressVirtual('attack', true)`). 3. Capture a
frame sequence at the hit (Playwright screenshots every 50 ms; SwiftShader is slow so judge timing from numbers, not fps).
4. Judge by eye on a real GPU when possible; SwiftShader frame times lie about feel.

## Verify by

- hit-stop returns to normal: after a swing `__game.hitStopTimer` (private in TypeScript, readable at runtime) goes back to <= 0 within 0.15 s.
- shake decays to 0: log `cam.camera.position` jitter over 0.5 s.
- every `AttackDef` has `windup >= 0.38`, a telegraph for AoE kinds (`aoe | stomp | slam | spore | dash` with `tele`), and no attack deals damage outside `active`.
