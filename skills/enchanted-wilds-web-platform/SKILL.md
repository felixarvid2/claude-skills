---
name: enchanted-wilds-web-platform
description: Compact browser-platform reference for The Enchanted Wilds - requestAnimationFrame loop and dt clamping, pointer lock, fullscreen, tab visibility and blur handling, WebGL context loss, gamepad, Web Audio unlock, localStorage limits and failure modes, mobile viewport, DPR, safe areas and orientation - with what the project already does and the small gaps worth filling. Use when a bug looks browser-specific (tab switch, resize, mobile, fullscreen, autoplay, storage), when adding fullscreen/gamepad/visibility pause, or when deciding how the game should behave across browsers and devices.
---

# Web platform notes (Enchanted Wilds)

Only what applies to a single-page Three.js + DOM game. Everything below is checked against `src/core/*`, `src/game/Game.ts` and `index.html`.

## Loop and time

- `renderer.setAnimationLoop(() => game.frame())` (set once in `Game.init`) drives everything; WebGL rAF pauses automatically in hidden tabs.
- `Game.frame`: `rawDt = min(0.05, clock.getDelta())`. The 50 ms clamp is the only protection against tab-switch spikes and slow software GL: with a big gap you get one 0.05 step, not a teleport.
  Gameplay uses `dt` (hit-stop scales it to `rawDt*0.08`), camera/UI/audio use `rawDt`. There is **no fixed-step accumulator**: systems are written to be dt-tolerant (damped smoothing `1 - exp(-k dt)`, capped collider speeds).
- Never use `setTimeout`/`setInterval` for gameplay timing (throttled to 1 Hz in background tabs); use accumulated game time (`engine.time`) or dt-decremented timers.
- `THREE.Clock` is used in `Engine.ts`; newer three releases deprecate it in favour of `THREE.Timer` (r183+, check the installed version before changing).
- Don't read layout (`offsetWidth`, `getBoundingClientRect`) in per-frame code; the HUD caches values.

## Visibility, blur, context loss (gaps worth closing)

| Event | Current behaviour | Recommendation |
|---|---|---|
| tab hidden | rAF stops; on return the first dt is clamped | add `document.addEventListener('visibilitychange', ...)` -> `game.pause()` when `hidden && mode === 'playing'` |
| window `blur` | `Input` clears all keys/actions (no stuck movement) | keep |
| pointer lock lost (Esc, alt-tab) | `Game` pauses via `pointerlockchange` | keep; pause menu has Resume |
| WebGL context lost | not handled (black canvas) | `canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); pause + show message })`, reload on `webglcontextrestored` or offer a reload button; most context losses are GPU resets or tab pressure |
| `resize` | `Engine.resize` sets renderer size + camera aspect on window `resize` | on mobile also listen to `visualViewport` resize/orientationchange; apply the resize at the **start** of a frame, never after drawing (black flash, see `threejs-web-game-pitfalls`) |

## Pointer lock (desktop)

`canvas.requestPointerLock()` needs a user gesture and is rejected right after the user pressed Esc (browser cooldown ~1 s): `Input.requestPointerLock` swallows the rejection; show "Click to continue" rather than retrying in a loop.
`movementX/Y` are raw device pixels: sensitivity is therefore independent of window size but varies by OS mouse setting: keep the in-game slider (`Settings.mouseSensitivity`) and invert-Y option.
Unlock in every non-playing mode (`Game.setMode`). Menus use the normal cursor.

## Fullscreen (not implemented yet)

The HUD lives in `#ui-root`, a sibling of the canvas, so fullscreen must target `document.documentElement` (or a wrapper containing both), not the canvas: `await document.documentElement.requestFullscreen()` from a click/key handler;
leave with `document.exitFullscreen()`; listen to `fullscreenchange` to update the settings checkbox and call `engine.resize()`. In fullscreen, Esc exits fullscreen first, then the pointer lock: do not treat that Esc as a pause key twice
(the lock-loss handler already pauses). iOS Safari has no element fullscreen for non-video: use "Add to Home Screen" and `display: standalone` in a manifest if ever needed.

## Gamepad (not implemented yet)

`navigator.getGamepads()` must be polled each frame (events only announce connect/disconnect). Add it inside `Input.update()`: map left stick to `move`, right stick to `look` (radial deadzone 0.15, sensitivity curve), face buttons to actions,
`standard` mapping only; `vibrationActuator?.playEffect` optional for hit feedback; remember the last-used device and swap prompt glyphs. Keep gameplay reading `Action`s only.

## Audio

`AudioContext` starts suspended until a user gesture. `Game` unlocks on the first `pointerdown`/`keydown` (`AudioManager.unlock`); iOS needs the resume inside the gesture handler (it is). Never create the context at module load.
`ctx.state` can go back to `suspended`/`interrupted` (phone call, tab discard): `unlock()` resumes when called again; call it on `visibilitychange` return too. See `enchanted-wilds-audio`.

## Storage

- Keys: `enchanted-wilds:save` (a few KB of JSON) and `enchanted-wilds:settings`. localStorage is ~5 MB per origin, synchronous, and **can throw** (private mode, blocked cookies, quota): every access is in try/catch and the game plays without it (`SaveSystem.save()` returns false).
- A different origin/port has its own storage: a save made on `localhost:5173` does not exist on `localhost:4173` (common test confusion). Hosted copies on different paths of the same origin share the key; the `enchanted-wilds:` prefix avoids collisions.
- Data is per browser profile; there is no cloud save. Export/import (copy JSON) could be added to Settings if wanted. IndexedDB is unnecessary at this size.
- Don't write on every frame; saves are event-driven plus a 45 s autosave.

## Mobile and viewport

- `index.html` viewport: `width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no`; `html, body {overflow:hidden}`; touch UI uses `touch-action:none`, `user-select:none`, `-webkit-tap-highlight-color: transparent`.
- Height: `100vh` on mobile includes the collapsing address bar; the canvas is `position:fixed; inset:0` and `Engine.resize` uses `innerWidth/innerHeight`, which is correct as long as you resize on `visualViewport` changes. For HUD edges add `env(safe-area-inset-*)` padding (not present yet) and `viewport-fit=cover` if you want edge-to-edge on notched phones.
- DPR: capped by quality (1/1.5/2). Phones with DPR 3 at 2 would still push 4x pixels: prefer `medium` as the mobile default (`TouchControls.supported()` could pick it).
- Orientation: the game is landscape-first; portrait shows the same layout scaled, check `mobile-portrait-game-ui`.
- Touch controls only on `(pointer: coarse)` + `ontouchstart` (`TouchControls.supported()`); desktop hybrids with touchscreens keep keyboard/mouse.

## Browser support baseline

ES2022 (`vite build target: 'es2022'`), WebGL2 (three 0.180 requires it), Pointer Events, Web Audio, `localStorage`. No WebGPU. Test in Chromium (SwiftShader headless), and spot-check Firefox and Safari (iOS) for audio unlock, pointer lock absence (iOS), and font loading.

## Verify by

- Switch tab for 30 s and back: no teleport, no stuck keys, audio resumes, game paused if you added visibility pause.
- Resize/rotate during play: canvas and HUD refit, no black flash, camera aspect correct.
- `localStorage` blocked (Playwright context with storage disabled or `Storage.prototype.setItem` throwing): game boots and plays, Save reports failure.
- Fullscreen toggle (if added): HUD visible inside fullscreen, pointer lock re-acquired by the next click.
