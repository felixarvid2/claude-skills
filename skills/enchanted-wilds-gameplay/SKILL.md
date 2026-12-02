---
name: enchanted-wilds-gameplay
description: Core loop, player controller and progression of The Enchanted Wilds - combo/heavy/dodge with i-frames, abilities and mana, xp/levels/stats, items and equipment, shop and weapon upgrades, quests, regions and gates - plus the end-to-end recipe for adding a quest, item, ability or region through the data tables. Use when changing how the player plays, balancing numbers, adding content that touches Progression/QuestDB/ItemDB/WorldData, or checking that a progression path is completable.
---

# Gameplay systems (Enchanted Wilds)

Player promise: explore a connected magical world, fight readable enemies, loot, return to Willowmere to prepare, unlock the
next gate/ability, face a stronger boss. Verb loop: **move + roll + strike/cast**; pressure comes from telegraphed enemies;
reward changes state (xp, coins, items, flags, abilities); failure = respawn at the last checkpoint (`state.data.checkpoint`).

## Player controller (`src/player/Player.ts`)

| System | Real values | Notes |
|---|---|---|
| Move | walk 6.2, sprint 9.6 m/s, jump 9.2, gravity 26 | camera-relative; `physics.resolve` + `groundHeight` (step height 0.6) |
| Combo | 3 swings, durations 0.42/0.42/0.62 s divided by weapon `speed`; hit window 0.28-0.55 (3rd 0.35-0.60) of the swing; damage x1/1.1/1.7; 3rd has +0.4 reach, knockback 9 | next click queues once swing is >35% done |
| Heavy | hold attack > 0.32 s to charge (max 1.1 s), release = AoE smash, damage x(1.8 + 1.4*charge) | cannot start while action-locked |
| Dodge | 0.42 s roll at 15 m/s, i-frames 0.34 s, cooldown 0.75 s, cancels combo | direction from move input, else facing |
| Abilities | `ABILITIES` in `src/game/Progression.ts`: bolt 8 mp/0.45 s, whirlwind 15/6 s, nova 25/10 s, bloom 30/18 s | unlocked by boss rewards via `unlockAbility` |
| Mana | costs deducted in `tryAbility`; regen `derivedStats().mpRegen` (2.5/s base) | "Not enough mana" toast + `ui:sfx error` |
| Damage taken | `receiveDamage`: `amount * 100/(100+defense*10)`, min 1; i-frames from dodge/hurt/respawn (1.5 s) | hurt stagger only if dmg >= 12 |
| Status | poison (dps 4*strength), slow 0.55x, freeze 0.2x via `applyStatus` | enemies call it through `PlayerTarget` |
| Lock-on | toggle `lockOn` (T / middle mouse), range 25 acquire, 32 drop | feeds `CameraRig.lockTarget` |

Order inside `Game.updatePlaying`: `player.update` -> `cam.update` -> `enemies.update` -> `combat.update` -> `world.update`.
Do not reorder: the camera must follow the final player position, projectiles read fresh enemy positions.

## Progression numbers (`src/game/Progression.ts`, `src/items/ItemDB.ts`)

- `xpToNext(level) = round(60 * level^1.55)`; level-up refills HP/MP. Max HP `100 + 12*(level-1) + bonusHp`, MP `50 + 6*(level-1) + bonusMp`.
- Weapon damage `base * (1 + 0.2*weaponLevel) * (1 + 0.04*(level-1))`; spell power scales `+5%/level`; `MAX_WEAPON_LEVEL = WEAPON_UPGRADES.length`.
- Non-stackable duplicates convert to half their value in coins (`addItem`). Quest items cannot be sold.
- Heart crystals / mana blooms are consumables that raise `bonusHp/bonusMp` permanently (`useItem`).

## Add things end to end (data tables first)

**New quest** (see `enchanted-wilds-save-quests-dialogue` for objective types and flags):
1. Add `QuestDef` to `QUESTS` in `src/quests/QuestDB.ts` (steps, `stepFlags`, `reward`, `next` for main chain).
2. Make every objective satisfiable: the NPC/location/boss/switch/spawn it names must exist in `src/world/WorldData.ts`.
3. Offer it: add a `case` in `buildDialogue` (`src/quests/Dialogue.ts`) with `action: () => q.startQuest(id)`, and add the giver to the
   `side` map in `Game.npcOffersQuest` so the "!" marker shows.
4. Verify: `__debug.state.data.quests` after driving it; no step is unreachable (checklist below).

**New item**: `ITEMS` entry (id, category, icon key, colour, value, stackable, stats) -> icon exists in `src/ui/icons.ts` ->
source it (chest/quest reward/`SHOP_STOCK`/drop table in `Game.wireEvents`) -> if weapon/armor, check `src/assets/models/weapons.ts` /
`player.ts` `ARMOR_LOOKS` has a look for the id.

**New ability**: `ABILITIES` entry + `case` in `Player.tryAbility` + VFX via `VfxApi` + `player:cast` handled in `src/audio/AudioManager.ts`
(`CAST_SOUNDS`) + HUD slot (`src/ui/Hud.ts`) + a reward in `BOSS_REWARDS` or quest `reward.abilities`.

**New region or gate**: `REGIONS` (`src/core/types.ts`), `CORRIDORS`/`ZONES` (`src/world/Terrain.ts`), `LOCATIONS`/`DOORS`/`SPAWNS`
(`WorldData.ts`), mood in `src/world/Environment.ts`, a builder in `src/world/regions/`, ambience/music mood in `src/audio/`, map art in
`src/ui/mapart.ts`. Details: `enchanted-wilds-world-building`.

## Progression path checklist (run before calling anything done)

Forest (Rowan -> Hollow goblins x4 -> Shrine lit -> Thornmaw -> `gate_forest_open`) -> Willowmere (Elin -> `gate_valley_open`) ->
Valley (3 rune pillars -> `valley_cave_open` -> Colossus; reward Crystal Sigil + Sunlit Lantern + Nova) -> Elin shows lantern
(`gate_swamp_open`) -> Swamp (2 beacons -> `swamp_temple_open` -> Morwen; Mire Sigil + Dawnbringer) -> castle gate (both sigils)
-> 5 knights -> `throne_open` -> Malgrath -> `game_complete` + victory after 5 s. Revisit rewards: Nova breaks the forest crystal
barrier (`barrier_forest_broken`) for the secret chest.

- [ ] every objective's target exists and is reachable on foot (corridors, ridge gaps, arena pockets in `Terrain.ts`)
- [ ] a gate can never be closed after you hold the key (flags are only set, never cleared)
- [ ] the player can always afford/reach what the next step needs (potions in shop, health pickups before boss arenas)
- [ ] dying mid-boss resets the boss and respawns at a checkpoint that is outside the arena
- [ ] saving mid-quest and Continue restores the same step (see save skill)

## Physics-tuning notes (custom physics, no engine)

- Feel changes go through constants at the top of `Player.ts`; keep gravity/jump/step consistent: apex = `JUMP_V^2/(2*GRAVITY)` = 1.63 m, so
  platforms/ledges must be < ~1.4 m above reachable ground; `STEP_HEIGHT` 0.6 in `Physics.ts` is auto-step.
- Movement is frame-rate dependent only through `dt` clamped to 0.05; there is no fixed-step accumulator. Colliders are 2D footprints
  with `minY/maxY`: a thin wall is safe because speeds (max 15 m/s dodge) times 0.05 s = 0.75 m, so keep collider half-width >= 0.4.
- Knockback is an impulse into `knock` decayed by `exp(-8 dt)`; never apply it to `position` directly.

## Verify by

- `__game.player.position`, `__debug.state.data.player` before/after an action; cooldowns in `__game.player.cooldowns`.
- Drive Attack x3 and read `player:attack` events, dodge and read `invulnerable`, cast with 0 mana and see the warning.
- Use `__debug.addXp(10000)` / `unlockAbility('nova')` to reach states quickly (dev build only).

References: `references/balance-tables.md` (damage/HP/xp/economy tables and how to sanity-check them).
