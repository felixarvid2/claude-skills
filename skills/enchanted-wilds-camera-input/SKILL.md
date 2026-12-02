---
name: enchanted-wilds-camera-input
description: Third-person camera and input layer of The Enchanted Wilds - CameraRig (orbit, shoulder offset, terrain/collider obstruction ray, lock-on, shake, snap on teleport) and the action-based Input with pointer lock, keyboard/mouse bindings, virtual stick/buttons for TouchControls (Android) and the dialogue/panel key rules. Use when changing camera feel or collisions, adding or rebinding an action, adding a touch button, debugging stuck keys, pointer-lock or Escape/pause problems, camera clipping into walls, or input that fires twice or in the wrong mode.
---

# Camera and input (Enchanted Wilds)

## CameraRig (`src/player/CameraRig.ts`)

Orbit camera around the player: `yaw`, `pitch` (clamped -0.35..1.15 rad), `distance` 6.5 m, focus point at player + 1.6 m, right shoulder offset 0.45 m, look sensitivity
`0.0025 rad/px * Input.mouseSensitivity`.

| Behaviour | Implementation | Tune here |
|---|---|---|
| Follow smoothing | focus eases with `damp(14)` in XZ and `damp(8)` in Y (frame-rate independent: `1 - exp(-lambda*dt)`) | never `lerp(a, b, 0.1)` per frame |
| Obstruction | `physics.raycast(focus, dir, distance)`: terrain + colliders with `blocksCamera`; wanted = `max(1.2, hit - 0.3)`; **pull in instantly, ease out** at `damp(3)` | tall solids need `blocksCamera:true`; the ray is thin: add a margin or extra rays if edges clip |
| Terrain guard | camera y >= terrain + 0.4 | |
| Lock-on | `lockTarget` (a `Vector3`): yaw eases to face it (`damp(6)`), pitch to 0.3 (`damp(3)`); player sets it from `Player` (toggle T / middle mouse, acquire 25 m, drop at 32 m or death) | keep the player in frame: never lock above 45 deg |
| Shake | `shake(amount)`, cap 1.2, amplitude `amount*0.25`, decay `exp(-9 dt)`; written **after** the base transform each frame | see game-feel skill |
| Teleport/respawn | `snapTo(target, yaw)` hard-cuts (`update(..., snap=true)`): always use it after `teleport` to avoid a slingshot | |
| Movement basis | `forward()` returns the XZ direction W moves (`-sin(yaw), 0, -cos(yaw)`); the player derives its heading from it | |

Update order in `Game.updatePlaying`: player first, then `cam.update(dt, player.position, input.look.x, input.look.y)`: follow after the target moved, never before.
In `dialogue`/`dead`/`menu` modes look input is zero (or the menu orbit camera runs in `Game.updateMenuCamera`).

Checklist when changing the camera:
- [ ] no jitter while sprinting (focus smoothing, not parenting the camera to the player)
- [ ] no clipping into trees/buildings/castle walls (walk the walls of the castle courtyard and the swamp boardwalks)
- [ ] boss arenas: camera never ends up inside the arena wall mesh or the boss; telegraphs stay visible (pitch >= 0.2 during fights)
- [ ] pitch cannot flip; sensitivity independent of window size (movementX is raw pixels)
- [ ] respawn/teleport has no whip

## Input (`src/core/Input.ts`)

Gameplay reads **actions**, never `KeyboardEvent`: `jump sprint dodge attack cast interact ability1-4 potionHealth potionMana inventory quests map pause lockOn`.

| Input | Action |
|---|---|
| WASD / arrows | `input.move` {x strafe, y forward}, length <= 1 (diagonals not faster) |
| Space, Shift, C or Alt, E or F | jump, sprint, dodge, interact |
| LMB / RMB / MMB | attack, cast (bolt), lockOn (only while pointer-locked) |
| 1-4, Q, R | abilities, health potion, mana potion |
| I or Tab, J or L, M, Esc or P, T | inventory, quests, map, pause, lock-on |

API: `isDown(a)` (held), `wasPressed(a)` / `wasReleased(a)` (edge, valid for the frame), `consume(a)` (so a later system does not also react), `endFrame()` clears edges and look.
`enabled` is true only in `playing`: menus never need to filter keys themselves. Key repeat is ignored for edges (`e.repeat`). `blur` clears everything (no stuck keys after alt-tab).
Keys are matched by `code` (physical position), so WASD works on AZERTY/QWERTZ only by position: show bindings from the same table in the Controls panel
(`Screens.ts` `controls-view`), and if you add rebinding, store `code`s in `Settings` and merge conflicts (swap, do not silently duplicate).

### Pointer lock (the usual source of "it stopped responding")

- First click on the canvas requests lock and does **not** attack (`mousedown` returns early when unlocked). Headless browsers lack pointer lock: the request is wrapped in try/catch,
  so tests drive `__game.input.pressVirtual(...)` instead.
- `Game` listens to `pointerlockchange`: losing lock while `playing` (Esc, alt-tab) calls `pause()`. Panels/menus call `exitPointerLock()` through `setMode`; `resume()` re-requests it
  (needs a user gesture: call it from a click/keypress handler).
- `requestPointerLock` returns a Promise in new browsers: `.catch(() => {})` (already done) or you get unhandled rejections after a quick Esc.
- Browsers swallow Esc when unlocking: the first Esc only releases the lock; do not rely on a `keydown` Esc to arrive in `playing`.

### Mode rules

- `DialogueBox` registers a capture-phase `keydown` that swallows Space/E/F/Enter/1-9 in `dialogue` mode (stops instant re-interaction and jump leaking).
- Keyboard edges (`wasPressed`) are recorded in every mode (only mouse buttons and the move axis are gated by `enabled`), which is how `Game.frame` closes panels and resumes from pause with the same key that opened them. A key handled by DOM UI (dialogue, settings inputs) must not also reach `Input`: swallow it in the capture phase or let `Input.onKey` skip inputs (it already ignores `<input>`/`<select>` targets).
- `interact` is consumed by the first system that handles it (`input.consume('interact')` in `Game.updatePlaying`).

### Touch controls (`src/core/TouchControls.ts`, Android)

Created only when `(pointer: coarse)` and `ontouchstart`; hidden outside `playing`. Left half = virtual stick -> `input.setVirtualAxis({x,y})` (radius 50 px, `null` on release),
right half = drag-look -> `input.addLook(dx*2, dy*2)`, buttons -> `input.pressVirtual(action, down)` for ability2-4, interact, cast (Bolt), potionHealth, dodge, attack, jump and the top row
inventory/quests/map/pause. Use pointer events with `setPointerCapture` and handle `pointercancel`/`pointerleave` (buttons release on all three).

Add a touch button: add `<button data-a="...">` in `TouchControls`, make sure the action exists in `Input.Action`, keep >= 52x40 px targets, avoid the HUD bottom row, test in a 844x390 viewport.
Add a new action: extend `Action`, `KEY_BINDINGS`, the Controls panel table, and touch if gameplay-critical; read it only through `Input`.

### Gamepad (not implemented)

If added: poll `navigator.getGamepads()` once per frame inside `Input.update()`, apply a **radial** deadzone (0.15) on sticks, map to the same `Action`s, and show
gamepad glyphs when the last input device was a pad. Do not duplicate gameplay logic.

## Verify by

- Playwright: `await page.evaluate(() => { const i = __game.input; i.pressVirtual('attack', true); })`, step frames, release; assert `player.cooldowns`/combo events.
- Hold W through a pause and resume: the player does not keep walking (keys cleared on blur; `enabled` false zeroes the axis).
- Mobile emulation (`hasTouch`, `isMobile`, 844x390): stick moves the player, look drag rotates `cam.yaw`, Attack/Jump buttons fire, no page scroll or zoom (`touch-action: none`, viewport meta in `index.html`).
- Walk into every wall type and see the camera pull in without seeing through geometry.
