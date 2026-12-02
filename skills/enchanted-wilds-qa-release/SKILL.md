---
name: enchanted-wilds-qa-release
description: Verification and release of The Enchanted Wilds - automated Playwright playthrough on SwiftShader (seeded saves, __game/__debug driving, per-region screenshots, console-error gate), mobile/touch checks, production build and preview, static hosting with base './', itch/GitHub Pages style packaging, and a release checklist built from the Definition of Done in docs/DESIGN_BRIEF.md. Use when asked to test, playtest, screenshot, verify a change in the running game, prepare a build, or ship; also before claiming any feature or fix works.
---

# QA and release (Enchanted Wilds)

Screenshots alone do not prove gameplay; compiling does not prove behaviour. Evidence = a build that ran, real input or state-driven scripts, screenshots you looked at, and an empty error log.

## 1. Serve a production build

```bash
npm run build                      # tsc --noEmit && vite build -> dist/ (base './', three split into its own chunk)
npx vite preview --port 4173 --strictPort &   # note the PID; pick a free port: other agents/tests may be running; kill by PID, never pkill -f
curl -s -o /dev/null -w "%{http_code}\n" http://localhost:4173/    # expect 200 before launching the browser
```
Use the dev server only when nobody else edits files (HMR reloads kill runs) and when you need `window.__debug` (it exists only under `import.meta.env.DEV`; the production build exposes `window.__game` only).

## 2. Playwright + SwiftShader

Use the global Playwright (`NODE_PATH=/opt/node22/lib/node_modules node test.mjs`) or the project's; never `playwright install`. Launch args:
`['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required']`.
Expect 1-20 fps: wait on **state**, hold input across many frames, do not assert timing or fps (see `playwright-webgl-testing` for general patterns, `enchanted-wilds-performance-debug` for budgets).
Pointer lock is not available headless; `Input` swallows the failure, and pause-on-unlock never fires.

Always attach: `page.on('console')` (collect `error`), `page.on('pageerror')`, `page.on('requestfailed')`. **A run with any console error or failed request fails**, however good the screenshots look.

### Seeding state (works on the production build)

The save lives in `localStorage['enchanted-wilds:save']` (`SaveData`, `version: 1`). `context.addInitScript` writes a stage fixture, then click **Continue**. This exercises the real load path and avoids long play.
Fixtures (flags/quests/position) and the full script: `references/playthrough.md`.

### Driving the game

| Need | How |
|---|---|
| wait for menu | `waitForFunction(() => __game?.mode === 'menu')` |
| start | click `text=New Game` or Continue; then `waitForFunction(() => __game.mode === 'panel' \|\| __game.mode === 'playing')` |
| move / fight | `__game.input.setVirtualAxis({x:0,y:1})`, `pressVirtual('attack', true)` for N frames then release (same path as touch) |
| teleport | `__game.player.teleport(x, z, yaw)` then wait ~1.5 s for the camera to settle and the culler to run |
| spawn a test enemy | `__game.enemies.spawnSummon('goblin', x, z, 'forest')` |
| read state | `__game.player.position`, `__game.quests.trackedQuest()`, `__game.quests.objectiveText(id)`, `__game.mode`, `__game.enemies.activeBoss` |
| skip ahead (dev server only) | `__debug.setFlag(...)`, `__debug.addItem(id, n)`, `__debug.unlockAbility('nova')`, `__debug.addXp(n)`, `__debug.state.data` |
| hide HUD for scenery shots | `document.getElementById('ui-root').style.visibility = 'hidden'` |

SwiftShader runs at a few fps and `Game.frame()` clamps dt to 0.05, so game-time effects last many real seconds.
After `startNewGame`/`respawn` the hero blinks for 1.5 game-seconds of i-frames: set `__game.player.iframes = 0`
before a screenshot, or the hero may be missing from it. Victory needs about 5 game-seconds after the last boss falls.

## 3. What to run, by scope

- **Narrow change**: the affected behaviour + affected viewports + console check. Say what you skipped.
- **Per-region visual pass**: teleport to 3 spots per region (landmark, combat, transition), desktop 1280x720 and mobile 390x844, screenshots viewed against `docs/reference/*.png` (score with `enchanted-wilds-art-direction`).
- **Progression pass** (before releases): seeded stage fixtures from `references/playthrough.md`: forest start -> post-Thornmaw -> valley -> swamp -> castle gate -> ending; at each: Continue works, tracker shows the right objective, gates match flags, boss spawns/does not spawn correctly.
- **Combat pass**: spawn each enemy type next to the player, attack, roll, die and respawn; assert `player:damaged` only during enemy `active` windows (log events through `__debug.bus` on dev), death -> `Respawn` button -> playing at checkpoint.
- **Boss pass**: for each boss set required flags, teleport into the arena, deal damage through `Combat` targets, assert phase changes (`boss:health.phase`), defeat flag, reward items, save.
- **UI pass**: every panel (I, J, M), pause menu buttons, settings sliders, shop buy/sell/upgrade, dialogue choices 1-9, Esc closes everything, nothing wider than the viewport.
- **Mobile pass**: `devices['Pixel 7']`-like context (`hasTouch`, `isMobile`), landscape 844x390 and portrait 390x844: touch controls visible in `playing` only, stick and buttons dispatch actions, no page scroll/zoom, HUD does not overlap controls (see `mobile-portrait-game-ui`).
- **Persistence pass**: save, reload, Continue restores position, quests, inventory, flags; a corrupt save string does not break the menu.
- **Soak**: 3-5 minutes of scripted movement/fighting at low quality: heap flat, no errors.

## 4. Release checklist (Definition of Done, brief section 15, made testable)

- [ ] `npm run build` passes (typecheck + vite) with no warnings you cannot explain; `npm run assets:validate` passes
- [ ] menu -> new game -> playable; Continue works; pause/resume; quit to menu
- [ ] movement, camera, combat (combo, heavy, dodge, spells), interaction (NPC, chest, switch, pickup, door) work
- [ ] 8 enemy types behave distinctly; 4 bosses beatable with phases; arenas contain the player
- [ ] regions connected through working gates in the intended order; no softlock (see save/quests skill review)
- [ ] main quest completes to `game_complete` and the victory screen; each side quest completes
- [ ] inventory, equipment, shop, weapon upgrades; map and quest log match state
- [ ] audio unlocks on first gesture; no autoplay warning; volume settings work
- [ ] low/medium/high render; mobile touch layout works; no console errors in any pass
- [ ] debug helpers gated (`__debug` dev-only; `__game` is intentionally exposed, harmless), no `console.log` spam, no API keys, no stray test files or screenshots committed
- [ ] bundle review: `dist/assets/*.js` sizes (three chunk ~0.7 MB min is normal), `chunkSizeWarningLimit` is 1500 kB in `vite.config.ts`

## 5. Hosting and packaging

`vite.config.ts` sets `base: './'` so `dist/` works from any folder or sub-path: **test it from a sub-path**, e.g. `npx http-server dist -p 8123 -c-1` and also `cp -r dist /tmp/x/play && serve /tmp/x` -> `http://localhost/play/`.
- GitHub Pages: publish `dist/` (Actions artifact or `gh-pages` branch); no server rewrites needed (single page). If the repo is project-scoped the `./` base already handles `/<repo>/`.
- itch.io / game portals: zip the **contents** of `dist/` (so `index.html` is at the zip root), HTML5 project, viewport 1280x720 with fullscreen button, "mobile friendly" off until touch is verified.
- claude.ai artifact: see `claude-artifact-game-publish` (CSP: Google Fonts link in `index.html` may need to be removed or self-hosted).
- Android: the web build is touch-ready; wrapping (TWA/Capacitor) is out of scope until requested.
- Fonts: `index.html` loads Google Fonts (Cinzel, Nunito). Offline/embedded hosts need fallbacks: the CSS stacks already fall back to Georgia/system-ui.

Never push or tag from this skill without being asked; releases follow `autonomous-github-release` / `cloud-session-github-ops`.

## Report format

Lead with the result. Then: commands run, build output summary, passes executed (and skipped with reason), screenshots viewed (paths), console errors (count + text), renderer numbers, defects found/fixed, residual risks.

References: `references/playthrough.md` (Playwright script and save fixtures).
