# Automated playthrough: script and save fixtures

Run against a production preview (`npm run build && npx vite preview --port 4173`). Node 18+. `NODE_PATH=/opt/node22/lib/node_modules node playthrough.mjs`
(or the project's Playwright). Put the script in the scratchpad/test folder you own, not in `src/`.

## Save fixtures (shape of `SaveData`, `version: 1`, from `src/game/GameState.ts`)

```js
const base = () => ({
  version: 1, savedAt: 0, playTime: 0,
  player: { level: 1, xp: 0, hp: 100, mp: 50, bonusHp: 0, bonusMp: 0, coins: 25, position: [0, 0, 330], yaw: Math.PI,
            abilities: [], equipment: { weapon: 'wooden_sword', armor: 'traveler_tunic', trinket: null }, weaponLevels: {} },
  inventory: { wooden_sword: 1, traveler_tunic: 1, health_potion: 2 },
  quests: {}, flags: {}, checkpoint: [0, 0, 330],
});
```

| Stage | Patch on `base()` | Expect after Continue |
|---|---|---|
| `forest_start` | `quests.main_1 = {status:'active', step:1, count:0}` | tracker: goblins in Bramble Hollow; boss Thornmaw not spawned (needs `forest_shrine_lit`) |
| `thornmaw` | add flags `forest_shrine_lit`, `switch_forest_shrine`, `loc_starting_glade`; `abilities:['bolt']`; step 3; position `[0,0,215]` | Thornmaw present; fight starts at arena radius 22 around (0, 200) |
| `plains` | flags `boss_thornmaw`, `gate_forest_open`, `gate_valley_open`, `region_plains`, `loc_village`; abilities `['bolt','whirlwind']`; level 3, coins 200; `main_1.step=5`; position `[0,0,30]` | Elin objective; Crystal Gate open; shop buyable |
| `valley` | previous + `quests.main_1 = completed`, `main_2 = {status:'active', step:2, count:0}`, `region_valley`, `loc_scholar_camp`; position `[170,0,0]` | Quill objective; pillars at (232,-58), (305,42), (318,-52) |
| `colossus` | previous + `switch_valley_rune_1..3`, `valley_cave_open`; position `[330,0,-10]` | Colossus arena (358,-10) reachable, seal gone |
| `swamp` | `boss_colossus`, abilities + `nova`, inventory `crystal_sigil:1, sunlit_lantern:1`, `main_3` step 1, `gate_swamp_open`, `region_swamp`; position `[-150,0,0]` | fog gate open, lurkers present |
| `castle_gate` | `boss_mire_queen`, `swamp_sigil:1`, `main_4` step 1; position `[0,0,-140]` | interact with gate: "Place the sigils" -> `gate_castle_open` |
| `throne` | `gate_castle_open`, `throne_open`, `main_4` step 3, level 10; position `[0,0,-270]` | Malgrath fight; `boss_hollow_king` -> victory after ~5 s |

Adjust ids against `src/world/WorldData.ts` and `src/quests/QuestDB.ts` when content changes (this table can drift: re-read them).

## Script skeleton

```js
import { chromium } from 'playwright-core';
const URL = process.env.URL ?? 'http://localhost:4173/';
const ARGS = ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--autoplay-policy=no-user-gesture-required'];
const fixtures = { /* build one entry per stage from the table above: { ...base(), quests: {...}, flags: {...} } */ };
const browser = await chromium.launch({ args: ARGS });
const errors = [];
async function stage(name, save, steps) {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 } });
  const page = await ctx.newPage();
  page.on('console', (m) => m.type() === 'error' && errors.push(`${name}: ${m.text()}`));
  page.on('pageerror', (e) => errors.push(`${name}: ${e}`));
  page.on('requestfailed', (r) => errors.push(`${name}: request failed ${r.url()}`));
  await ctx.addInitScript(([k, v]) => { localStorage.setItem(k, v); localStorage.setItem('enchanted-wilds:settings', JSON.stringify({ quality: 'low' })); }, ['enchanted-wilds:save', JSON.stringify(save)]);
  await page.goto(URL);
  await page.waitForFunction(() => window.__game?.mode === 'menu', null, { timeout: 120000 });
  await page.click('text=Continue');
  await page.waitForFunction(() => window.__game.mode === 'playing', null, { timeout: 60000 });
  await page.waitForTimeout(1500);                       // camera, culler, enemy spawn settle (slow software GL)
  await steps(page);
  await page.screenshot({ path: `out/${name}.png` });
  await ctx.close();
}
await stage('forest_start', fixtures.forest_start, async (page) => {
  const q = await page.evaluate(() => __game.quests.objectiveText('main_1'));
  console.log('objective:', q);
  // fight: spawn a goblin 3 m in front, hold attack for ~60 frames
  await page.evaluate(() => { const p = __game.player.position; __game.enemies.spawnSummon('goblin', p.x, p.z - 4, 'forest'); });
  await page.evaluate(() => __game.input.pressVirtual('attack', true));
  await page.waitForTimeout(3000);
  await page.evaluate(() => __game.input.pressVirtual('attack', false));
});
await browser.close();
console.log(errors.length ? `FAIL ${errors.length} errors\n${errors.join('\n')}` : 'PASS');
process.exit(errors.length ? 1 : 0);
```
`spawnSummon` kills count as normal kills for quests (event `enemy:killed`; summoned enemies give 0 xp). Use positions the scenery does not block.

## In-engine completion run (dev server, `__debug` available)

Drive the full main chain without playing combat by hand, to prove the quest graph is completable:

```js
await page.evaluate(() => {
  const { setFlag, unlockAbility } = window.__debug;
  const g = window.__game;
  // 1. talk steps via the real API
  g.quests.onTalk('elder_rowan');
  setFlag('switch_forest_shrine');                 // what SwitchEntity sets when you use the shrine
  unlockAbility('bolt');
  setFlag('boss_thornmaw');
  g.quests.evaluate();
});
```
Continue stage by stage (talk -> switches -> boss flags -> items), asserting after each `evaluate()` that `state.data.quests.main_N.step` advanced and that `objectiveTarget()` is non-null. Finish by checking `flags.game_complete`.
This does not replace fights: run the combat/boss passes separately.

## Evidence manifest (optional, for large passes)

Write `out/manifest.json` listing `{ stage, viewport, screenshot, errors, objective, mode }` per capture and fail if any entry is missing or any `errors` is non-empty. Use a fresh output dir per run so old screenshots are never mistaken for new ones.

## Mobile variant

Replace the context with `{ viewport: { width: 844, height: 390 }, hasTouch: true, isMobile: true, deviceScaleFactor: 2 }`. Assert `document.getElementById('touch-controls')?.classList.contains('on')`, then dispatch
pointer events on `.tc-btn[data-a="attack"]` (`page.dispatchEvent(sel, 'pointerdown')` / `'pointerup'`) and check the cooldown/attack event; drag the left zone with `page.touchscreen`-style pointer events to move.
