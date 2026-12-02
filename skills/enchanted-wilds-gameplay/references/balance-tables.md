# Balance tables and sanity checks

Numbers below were read from the code at the time of writing; re-read the source before relying on them
(`src/game/Progression.ts`, `src/items/ItemDB.ts`, `src/enemies/EnemyConfig.ts`, `src/enemies/bosses.ts`, `src/player/Player.ts`).

## Player damage per hit (level 1, no upgrades)

`damage = weapon.damage * (1 + 0.2*weaponLevel) * (1 + 0.04*(level-1))`, then +-10 % variance and a 10 % crit at x1.5.

| Weapon | dmg | speed | reach | spellPower |
|---|---|---|---|---|
| Oak Training Sword (start) | 9 | 1.0 | 2.2 | 1.0 |
| Ironleaf Sword (shop 150) | 15 | 1.0 | 2.3 | 1.0 |
| Briar Cleaver (forest secret chest) | 24 | 0.8 | 2.9 | 0.9 |
| Prism Edge (Quill side quest) | 22 | 1.15 | 2.4 | 1.2 |
| Dawnbringer (Mire boss quest) | 30 | 1.05 | 2.5 | 1.35 |

Combo multipliers 1 / 1.1 / 1.7; heavy 1.8 to 3.2 with full charge; whirlwind 0.75 per 0.22 s tick (radius 3.6); bolt
`14*spellPower + 0.3*damage`, nova `22*spellPower + 0.8*damage` (radius 9, freezes 2.5 s).

## Enemy and boss health (`ENEMY_CONFIGS`, boss constructors)

| Enemy | HP | xp | Damage (per attack) | Notes |
|---|---|---|---|---|
| goblin | 42 | 14 | 10 / 8 combo | spear variant 34 hp throws 9 |
| mushroom (Sporecap) | 38 | 12 | 7 spores AoE r3 | big variant splits |
| wolf | 48 | 20 | 13 lunge | flanks, 7.2 m/s |
| sprite (Crystal Wisp) | 30 | 18 | 9 shard / 7x3 fan | flying kiter |
| guardian | 170 | 55 | 24 slam r3.2 | poise vs melee/spell |
| dragonfly | 32 | 16 | 11 dive | flying |
| lurker | 80 | 34 | 12 spit / 16 stomp | swamp |
| knight | 115 | 42 | 14 / 12 / 17 thrust | castle |
| Thornmaw | 600 | | | phases at 50 % |
| Prism Colossus | 1100 | | | 60 % and 30 % |
| Morwen | 1500 | | | 50 % |
| Malgrath | 2400 | | | 66 % and 33 % |

Hits-to-kill sanity: goblin 42 hp / 9 per swing = 5 light hits, about 2 combos. Thornmaw 600 hp / 9 = 67 hits at level 1; the player
should arrive at level 3-4 with an iron sword (15 * 1.08 = 16 per hit, 38 hits). If you add content, compute hits-to-kill for the
weapon the player is expected to hold at that point and keep it in 5-8 for trash, 30-60 for bosses.

## Economy

- Start 25 coins. Kill drop: 55 % chance of `2 + floor(rand*6 + xp*0.15)` coins (`Game.wireEvents`). Chests 30-120 coins.
- Shop: potion 25, greater potion 60, Ironleaf Sword 150, Wolfhide 100, Ironleaf Mail 320, Amber Charm 140.
- Weapon upgrades: +1 60c + 2 ore; +2 140c + 3 ore + 3 shards; +3 260c + 5 shards + 3 moss. Total 460 coins and materials from three regions:
  the sink only works if materials are dropped (wolf_pelt, crystal_shard, iron_ore, swamp_moss tables in `Game.wireEvents`).
- Defense formula `100/(100 + 10*def)`: Wolfhide (3) = 0.77x damage taken, Ironleaf Mail (6) = 0.63x, Prismguard Plate (10) = 0.5x; defense can never reach immunity.

## XP curve

`xpToNext(L) = round(60*L^1.55)`: L1 60, L2 176, L3 329, L4 514, L5 727, L8 1,506, L10 2,129. Quests and bosses are the main xp
sources (main quests 120-1000 xp, bosses 150-450): after content changes, play-script a clear and log the level at each boss; target
levels about 3, 6, 8, 10 for Thornmaw, Colossus, Morwen, Malgrath.

## Quick tuning protocol

1. Change one constant. 2. Run a scripted fight via `__debug` (set level, equip weapon, spawn via `__game.enemies.spawnSummon(type, x, z, region)`).
3. Record time-to-kill, damage taken, potions used. 4. Compare with the targets above. Write numbers in the commit message, not in docs.
