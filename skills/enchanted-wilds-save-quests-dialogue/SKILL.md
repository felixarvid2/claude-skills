---
name: enchanted-wilds-save-quests-dialogue
description: Persistence, quests and conversations in The Enchanted Wilds - the versioned localStorage save (GameState, SaveSystem.migrate), world-flag naming conventions (chest_, switch_, loc_, region_, pickup_, gate_, boss_), QuestDB objective types and stepFlags, QuestSystem evaluation, code-built dialogue nodes with side effects, and softlock/completability checks. Use when changing what is saved, bumping SAVE_VERSION, adding a flag, quest, objective type or NPC conversation, or debugging a quest that will not advance, a lost save, or a dialogue dead end.
---

# Save, quests and dialogue (Enchanted Wilds)

## Save system

- All persistent data is `state.data: SaveData` (`src/game/GameState.ts`): `version`, `savedAt`, `playTime`, `player{level, xp, hp, mp, bonusHp, bonusMp, coins, position, yaw,
  abilities[], equipment{weapon, armor, trinket}, weaponLevels}`, `inventory` (id -> count), `quests` (id -> `{status, step, count}`), `flags` (name -> true), `checkpoint`.
  Save **ids, numbers and flags, never objects/meshes/functions**; rebuild the world from data on load.
- `SaveSystem` (`src/game/SaveSystem.ts`): key `enchanted-wilds:save` (settings are a separate key `enchanted-wilds:settings`), `hasSave()`, `peek()`, `save()` (try/catch, returns false on quota/private mode),
  `load()`, `newGame()`, `clear()`. `migrate(raw)` returns `null` for corrupt data or `version > SAVE_VERSION` (never load a newer save), otherwise deep-merges known sections over
  `defaultSave()` so new fields get defaults, then validates `position` (3 finite numbers), `checkpoint`, `abilities`.
- Autosave: every 45 s while alive, on `quest:completed`, `chest:opened`, `switch:activated`, boss defeat, respawn and quit-to-menu (`Game.save`). `Game.save` does nothing before a game has started or in the menu, and stores the
  position/yaw only while the player is alive (so a death never saves a corpse position).
- `Game.continueGame()` re-validates after load: drops quests that no longer exist in `QUESTS`, restarts `main_1` if missing, calls `quests.evaluate()`, `enemies.resetAll()`.

### Changing the save format (procedure)

1. Additive change (new optional field): add to `SaveData`, `defaultSave()` and the merge in `migrate()`; no version bump needed because defaults fill in.
2. Breaking change (rename, type change, new meaning): bump `SAVE_VERSION`, add a numbered step (`if (raw.version < 2) { ...transform... }`) **before** the merge; keep the old branch forever.
   Write the migration from the *old* shape you actually shipped, and test it with a stored old JSON blob.
3. Never trust numbers from JSON: coerce (`Number.isFinite`), clamp `hp/mp` to derived max after load (`applyState` does), filter inventory ids not in `ITEMS` (unknown items would crash the UI).
4. Test: (a) fresh game, (b) save at each region, reload page, `Continue`; (c) old-version fixture; (d) corrupt string `{"version":` -> Continue is disabled or falls back with a toast;
   (e) `localStorage` unavailable: game still plays.
5. Suggested hardening (not implemented): write to a temp key then swap, keep `enchanted-wilds:save.bak`, tell the player when `save()` fails.

## Flag conventions (all booleans in `state.data.flags`; set only through `setFlag`, which emits `flag:set` so quests re-evaluate)

| Prefix / name | Set by | Meaning |
|---|---|---|
| `chest_<chestId>` | `ChestEntity` | looted |
| `switch_<switchId>` | `SwitchEntity` | shrine/pillar/beacon activated |
| `loc_<locationId>` | `World.update` | location discovered (map + `reach` objectives) |
| `region_<regionId>` | `QuestSystem` on `region:entered` | region visited (`region` objectives, map) |
| `pickup_<pickupId>` | `PickupEntity` | collected |
| `boss_<id>` (`BossDef.defeatedFlag`) | `Game` on `boss:defeated` | boss dead for good (`boss_thornmaw`, `boss_colossus`, `boss_mire_queen`, `boss_hollow_king`) |
| `gate_*_open`, `valley_cave_open`, `swamp_temple_open`, `throne_open`, `barrier_forest_broken` | quest `stepFlags`, `DoorEntity`, Nova | `DoorDef.openFlag` |
| `forest_shrine_lit` | `main_1` step flag | allows Thornmaw to spawn |
| `game_complete` | `main_4` last step | ending reached |

New flags: lower snake case, prefix by category, **never cleared** (monotonic world state avoids softlocks), documented in the table above (update this skill), and set in exactly one place.

## Quests (`src/quests/QuestDB.ts`, `QuestSystem.ts`)

`QuestDef { id, name, kind: 'main'|'side', region, giver, summary, steps: Objective[], stepFlags?, reward{xp, coins, items, abilities, flags}, next? }`. Progress per quest: `{status, step, count}`.

| Objective | Satisfied when | Notes |
|---|---|---|
| `talk {npc}` | `QuestSystem.onTalk(npc)` while it is the current step | event-driven; "!" marker via `npcHasObjective` |
| `deliver {npc,item,count}` | talk with items present; items are removed | quest items are category `quest` and cannot be sold |
| `kill {enemy,count,region?}` | `count` kills **after the step became active** (`p.count++` on `enemy:killed`) | spawn totals must exceed `count`; enemies killed earlier do not count |
| `collect {item,count}` | `itemCount(item) >= count` (also true if collected before the quest started) | level-up of count from `item:added` re-evaluates |
| `switch {ids}` | all `switch_<id>` flags | tracker shows n/m |
| `boss {boss}` | `hasFlag(BossDef.defeatedFlag)` | |
| `reach {location}` / `region {region}` | `loc_`/`region_` flags | |
| `flag {flag}` | any flag | e.g. castle gate opened by sigils |

`stepFlags[i]` are set when step `i` completes (this is how gates open). `evaluate()` loops (max 20) so several satisfied steps chain. Completing a quest pays `reward`, saves
(`quest:completed` -> `Game.save`), and starts `next`. HUD tracker = first active main quest (`trackedQuest`), world marker from `objectiveTarget` (resolves NPC/location/boss/switch positions
from `WorldData`; add a case in `resolveTarget` for any new objective type or the marker silently disappears).

### Add a quest (checklist)

- [ ] `QuestDef` with player-facing `text` per step (imperative, says where: "Light both Mire Beacons")
- [ ] every referenced id exists (`NpcId`, `EnemyType`, `BossId`, switch ids, location ids, item ids): TypeScript catches most
- [ ] giver dialogue `case` offers it (`action: () => q.startQuest(id)`), remembers the answer (`qs[id]`), and says something useful in each state (active, advanced, completed, afterwards)
- [ ] `Game.npcOffersQuest` side map has the giver (marker)
- [ ] rewards exist in `ITEMS`; abilities exist in `ABILITIES`
- [ ] reachable and completable in order (see `enchanted-wilds-world-building` reachability audit)
- [ ] new objective type: add to `Objective`, `isSatisfied`, `objectiveText`, `resolveTarget`, Panels quest log text, and a Playwright test

Re-entrancy pitfall (a real bug that skipped boss steps): `setFlag` emits `flag:set`, which re-runs
`QuestSystem.evaluate()` synchronously. When a step completes, increment `step` (and mark `completed`) **before**
setting its `stepFlags`, otherwise the nested evaluate advances the same quest a second time. Any new code that
sets flags from inside quest logic must follow the same order.

## Dialogue (`src/quests/Dialogue.ts`, `src/ui/DialogueBox.ts`)

Nodes are built in code per NPC by `buildDialogue(npcId, ctx, advanced)`: `{speaker, text, choices: [{label, next?, action?}]}`; a choice without `next` closes the dialogue; `action` runs first (start a quest,
open the shop via `ctx.openShop`). `Game.talkTo` calls `quests.onTalk` first and passes `advanced` so the line reflects what just happened.

Rules:
1. Evaluate state top-down from most specific (just-advanced) to the generic idle line; **every NPC has a final fallback** so there is never an empty node.
2. Costs/rewards go on the choice `action` (once), never on a node the player can revisit.
3. Keep lines short (<= ~220 chars; the box types at 55 cps); names and place names must match `WorldData`; no spoilers that contradict the current step.
4. Branches converge or end: no choice leads to a node without a leave option. Add `{ label: 'Farewell.' }` through the `line()` default.
5. Dialogue never mutates state except through `Progression`/`QuestSystem`; flags are read with `hasFlag`.
6. Long conversations: keep the graph small (<= 3 levels); if NPC text grows beyond code ergonomics, move to data, but keep the same `DialogueNode` shape so `DialogueBox` and tests are unchanged.

## Softlock and completability review (run on any change to quests, gates or spawns)

- Walk the main chain in `QUESTS` (`main_1` -> `main_4`) and for each step list what must be true to complete it and where it becomes true.
- Items: the lantern and sigils are quest rewards; make sure losing them is impossible (quest items are not sellable, `deliver` only takes what it names).
- Counted kills: enemies are not respawned during play, so `kill` steps need spare spawns (current: castle knights 5 = objective 5: killing one early would strand the step until a death/continue
  respawns the group: prefer count < spawns or make the step start before the player can reach them).
- Gates: every `openFlag` is set by some step; no required item is inside a region that is closed until that item is obtained.
- Death: `resetAll()` respawns non-boss enemies; defeated bosses stay defeated (`defeatedFlag`); an unfinished boss resets. Checkpoint exists before each arena.
- Save/continue in the middle of each step restores a state where the step can still be completed.

## Verify by

- Dev script: `__debug.state.data.quests`, `__debug.setFlag('...')`, `__game.quests.evaluate()`; drive each main step programmatically and assert `quests.main_N.status` flips.
- Save, `location.reload()`, Continue: `JSON.stringify(state.data)` equals the pre-reload value except `savedAt`.
- Dialogue walk: for each NPC and each quest state, call `buildDialogue(...)` and traverse all choices with a script; assert depth finite and no empty `choices`.
