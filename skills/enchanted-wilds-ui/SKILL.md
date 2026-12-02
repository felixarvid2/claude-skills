---
name: enchanted-wilds-ui
description: DOM/CSS interface of The Enchanted Wilds (everything inside #ui-root - Hud, Panels, DialogueBox, Screens, MapView, icons.ts SVG icons, TouchControls) - mode-driven visibility, event-driven HUD updates, the GameApi contract, responsive/touch layout, focus and keyboard rules, and a Playwright click-through. Use when adding or changing any menu, HUD element, panel, tooltip, notification, icon, dialogue UI, map feature or touch button, or when a UI element overlaps, misses an event, or does not work on phone.
---

# UI (Enchanted Wilds)

Fantasy-themed DOM + CSS over the canvas: navy/gold/parchment theme (`:root` tokens at the top of `src/ui/styles.css`: `--navy-*`, `--gold`,
`--parch`, `--hp`, `--mp`, `--xp`; fonts Cinzel/Nunito loaded in `index.html`). Everything mounts in `#ui-root` (`pointer-events:none`
on the root, `auto` only on interactive pieces) so it never steals canvas input.

## Architecture

| File | Role |
|---|---|
| `src/ui/UI.ts` | owns the pieces; `bus.on('game:state')` toggles `.show` on screens/panels/HUD per mode; delegated hover/click sounds; blocks the context menu |
| `src/ui/Hud.ts` | bars, ability slots, dodge cooldown, potions, minimap canvas, quest tracker, objective marker, boss bar, prompt, toasts, banners, floating damage numbers |
| `src/ui/Panels.ts` | inventory/equipment, quest log, map, shop + upgrade, controls panels (`PanelId` in `src/game/GameApi.ts`) |
| `src/ui/DialogueBox.ts` | typewriter text (55 cps), numbered choices; capture-phase `keydown` swallows Space/E/F/Enter/1-9 in `dialogue` mode |
| `src/ui/Screens.ts` | loading, main menu, settings, credits, pause, death, victory, confirm modal |
| `src/ui/MapView.ts`, `mapart.ts` | region map drawn from `REGIONS`, `LOCATIONS`, `DOORS`, `BOSSES` and `loc_/region_` flags |
| `src/ui/icons.ts` | procedural SVG: `itemIcon(def)`, `abilityIconSvg`, `icon(name)` (`UI_ICONS`) |
| `src/ui/dom.ts` | `h()`, `btn()`, `esc()`, `sfx()`, `fmtTime`, `clamp01` |
| `src/ui/dev/harness.html` | standalone UI harness with a fake `GameApi` (no 3D): fastest place to iterate on layout |

## The contract: UI reads state, never owns it

`GameApi` (`src/game/GameApi.ts`) is all the UI may use: `engine, input, player, world, quests, enemies, cam, mode, panel, dialogue,
focusedInteractable, fps` plus actions `startNewGame, continueGame, hasSave, save, pause, resume, openPanel, closePanel, chooseDialogue,
respawn, quitToMenu`. Game state is `state.data` (`src/game/GameState.ts`); mutate through `Progression` functions
(`useItem`, `equip`, `buy`, `sell`, `upgradeWeapon`), which emit the events other systems need. UI code never changes `state.data` directly
and never gates simulation rules; it emits intents.

Event-driven updates (`bus.on`): `notify` -> toast, `region:entered` -> banner, `location:discovered`, `player:levelup`, `enemy:damaged` ->
floating number, `player:damaged/healed`, `coins:changed` -> bump, `quest:started/updated` -> tracker pulse, `game:state` -> mode classes.
Per-frame updates only compare cached values (`this.last`) and write the DOM when something changed: keep that pattern; never rebuild `innerHTML`
every frame, never read layout (`offsetWidth`) in `update()` except for the deliberate restart-animation trick.

## Rules (learned from the code and the sibling UI skills)

1. Hierarchy: HP/MP/XP and the 4 ability slots + dodge are always visible; secondary info (tracker, minimap, potions) hides first on small screens (see the
   `@media` blocks at the end of `styles.css`: <= 1100, 860, 560 px wide; <= 520 px tall).
2. Stable layout: reserve space for changing numbers (no resizing bars); use `transform`/`opacity` for animation; honour `prefers-reduced-motion` (already global).
3. Text fit: `font-size: clamp(12px, 0.5vw + 0.55vh + 4px, 24px)` on `#ui-root`; size everything in `em`. Test long item/quest names; truncate with ellipsis, never overflow.
4. Targets: >= 44 px on touch (`@media (hover:none)` removes hover transforms); panels become full-screen sheets under 860 px.
5. Modes decide what exists: `loading/menu/paused/panel/dialogue/dead/victory` classes; a panel must close with Esc and with its own button, and returning to
   `playing` must restore pointer lock (`Game.resume` does).
6. Every button works or is `disabled` with a `title` explaining why. Use `btn()` so click sounds and `stopPropagation` are consistent.
7. Icons are procedural SVG tinted by `ItemDef.color`: a new item needs an icon key that `itemIconSvg` knows, else a fallback shows. No image files.
8. No text baked into images; escape dynamic strings with `esc()` when using `innerHTML`.
9. Keyboard/gamepad focus: panels are tab/arrow reachable (buttons are real `<button>`s); dialogue also accepts 1-9. Never trap focus in the HUD.
10. Colour is never the only signal: hazards/ready/cooldown also change shape, text or icon (cooldown shows a number).

## Add a HUD element or panel (procedure)

1. Define the data source: an existing `GameApi` member or a new `bus` event (add to `GameEvents` first, see `enchanted-wilds-save-quests-dialogue`).
2. Build DOM once in the constructor (cache refs), update in `update(dt)` with a changed-value guard, or from a `bus.on` handler.
3. Style with the tokens; add the three responsive rules; put the new element in an existing zone (`hud-tl`, `hud-tr`, `hud-bottom`, toasts) to avoid overlap.
4. New panel: extend `PanelId`, add `renderXxx` to `Panels.ts`, a tab/button that calls `game.openPanel('xxx')`, and add the key to `Input` if it needs one.
5. Test in the harness (`npx vite` then `/src/ui/dev/harness.html`) at 1280x720, 390x844 and 844x390.

## Touch

`src/core/TouchControls.ts` creates `#touch-controls` only when `matchMedia('(pointer: coarse)')` and `ontouchstart`: left zone = virtual stick
(`input.setVirtualAxis`), right zone = camera drag (`input.addLook`), buttons call `input.pressVirtual(action, down)`. Pointer capture is used, and
`pointercancel` ends the gesture. Controls are hidden outside `playing` (`Game.setMode`). HUD must keep the stick/buttons zones clear (bottom corners).

## Playwright click-through (copy and adapt)

```ts
await page.goto(url); await page.waitForFunction(() => (window as any).__game?.mode === 'menu');
await page.click('text=New Game');                     // opens the controls panel (if a save exists, a confirm sheet may appear first: check Screens.ts newGame)
await page.waitForFunction(() => (window as any).__game.mode === 'panel');
await page.keyboard.press('Escape');                   // close -> playing
for (const k of ['KeyI', 'KeyJ', 'KeyM']) { await page.keyboard.press(k); await page.screenshot({ path: `ui-${k}.png` }); await page.keyboard.press('Escape'); }
await page.keyboard.press('Escape');                   // pause
await page.click('text=Save Game');
```
Pointer lock is unavailable headless (`Input.requestPointerLock` swallows the error), so pause-on-unlock does not fire; drive modes through `__game`.
Assert: no element wider than the viewport (`document.documentElement.scrollWidth <= innerWidth`), no overlapping `.hud-*` rects, every `button` in a shown panel has a handler (click it, expect state change).

## Verify by

- Each mode screenshot at desktop and 390x844: nothing clipped, nothing under the notch/touch zones, text readable.
- `bus` events produce the toast/banner exactly once; `coins:changed` bumps the counter; boss bar is shown while `game.enemies.activeBoss` is set (`Hud.updateBoss`) and gone after the boss dies.
- Console clean; `document.querySelectorAll('#ui-root *').length` stable over 60 s (no DOM leak).
