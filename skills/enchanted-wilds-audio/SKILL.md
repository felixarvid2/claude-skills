---
name: enchanted-wilds-audio
description: Procedural WebAudio architecture of The Enchanted Wilds (src/audio) - AudioManager buses, voice cap and per-key throttling, SFX recipes built from oscillators and filtered noise, generative music with a lookahead scheduler and crossfading mood tracks, region ambience beds, ducking, autoplay unlock - and how to add a sound for a new bus event. Also an optional fal.ai audio add-on with guardrails. Use when adding or changing any sound, music mood, ambience, volume setting, or when audio is silent, clicking, stacking, too loud or leaking after pause.
---

# Audio (Enchanted Wilds)

Everything you hear is synthesised at runtime from oscillators, filtered noise and envelopes: **no audio files, no decode step, no licences, no loading errors.** Gameplay never calls the
audio engine; it emits bus events and `AudioManager` listens. Keep it that way.

## Architecture (`src/audio/`)

```
AudioContext
 └ DynamicsCompressor (-12 dB, ratio 3, attack 4 ms, release 250 ms)
    └ master gain  (settings.masterVolume)
       ├ musicBus (x1.6 trim * settings.musicVolume) ─ Music: duck gain ─ one Track per mood
       ├ sfxBus   (settings.sfxVolume)               ─ one-shot voices
       └ ambBus   (x0.6 trim * settings.sfxVolume)   ─ Ambience beds + random events
 shared: reverb (feedback delay network) send per voice, 2 s white + brown noise buffers created once
```

| File | Role |
|---|---|
| `AudioManager.ts` | builds the graph on the first user gesture (`unlock()` from `pointerdown`/`keydown` in `Game`); maps bus events -> SFX; `update()` picks music/ambience targets from mode/region/combat/boss; `applyVolumes()` on `settings:changed` |
| `sfx.ts` | helpers (`tone`, `noise`, `pluck`, `bell`, `padTone`, drums, `voice`, `sweep`, `createReverb`, `createNoise`, `mtof`, `rand`, `pick`) and the `SFX` recipe table; each recipe `(bus, startTime, ...) => durationSeconds` |
| `music.ts` | `Music` with named `Track`s; `SPECS` per mood: `menu, forest, plains, valley, swamp, castle, dead, victory, boss`; `specFor(key)` also resolves `region:<id>` (the mood as is) and `combat:<id>` (same mood, bpm x1.15, no melody, pulse bass, driving drums) |
| `ambience.ts` | `Ambience`: looping filtered-noise beds per region + random events (birds, insects, chimes, frogs, echoes), crossfaded; beds released ~8 s after silence |

### Rules that keep it stable (already encoded; do not break)

1. **Autoplay:** the context is created/resumed only in `unlock()`; every public method is a no-op before that and wrapped in try/catch ("audio is optional"). Call `unlock()` from a real gesture.
2. **Voice cap:** `MAX_VOICES = 12` simultaneous one-shots; non-priority sounds are dropped when full; `priority=true` (level up, boss start, quest done, death, victory) always plays.
3. **Throttle per key:** `play(key, gap, priority, fn)` ignores a repeat of `key` within `gap` seconds (footstep 0.2, hit 0.05, attack 0.1, coins 0.12, hover 0.12). Without it, 20 enemies hit in one frame = 20 voices.
4. **Voice lifetime:** every sound goes through `voice(bus, t, dur, wet)` which registers its gain nodes for disconnect `dur + 0.3 s` (reverb send `+3 s`) in `pending`; `sweep(pending, now)` runs each frame. A recipe must return an accurate duration.
5. **Variation:** randomise pitch/gain slightly (`rand(0.92, 1.1)`) so repeats do not machine-gun; footsteps vary by `surface`.
6. **Scheduling uses `AudioContext.currentTime`**, never `setTimeout` or frame time; schedule at `now + 0.01` so the start is never in the past.
7. **Music:** each Track runs its own lookahead sequencer (`LOOKAHEAD = 0.15 s`, scheduled from `update(now)` each frame) generating pads, a scale-constrained melody random walk, bass and drums
   from the spec (`root, scale, bpm, prog, density, lead, pad, bass, drums`). `setTargets({ 'region:forest': 0.5, 'combat:forest': 1 }, 2.5)` crossfades tracks (levels, fade seconds); silent tracks are
   disposed after 6 s; `setDuck(level)` dips the whole music bus (paused 0.35, panel 0.45, dialogue 0.55).
8. **Mix:** music sits below SFX (trim and spec peaks), compressor limits the sum, volume sliders are 0..1 gains (square them if you add a UI slider that feels top-heavy).
9. **Pause/visibility:** music and ambience duck, they do not stop; the context keeps running. If you add a "mute when tab hidden" feature, `ctx.suspend()` on `visibilitychange` and resume on return, and never create duplicate sources on resume.

## Add a sound for a new event (procedure)

1. Make sure a typed bus event exists (`GameEvents` in `src/core/EventBus.ts`); emit it from the owner system at the exact moment of the visual (same frame).
2. Write the recipe in `sfx.ts` inside `SFX`: pick a source (`tone` for pitched, `noise` with a filter for air/impact, `pluck`/`bell` for magic), shape with envelope (fast attack 2-10 ms, exponential decay),
   layer 2-3 components (transient + body + tail), return its duration. Magic = bell/pluck + shimmer noise; metal = detuned square/saw + highpass noise; wood/stone = low sine glide + short noise.
3. Wire it in the `AudioManager` constructor: `bus.on('your:event', () => this.play('key', gap, priority, (b, t) => SFX.yourSound(b, t)))`. Choose `gap` (>= 0.05 for hits, 0.3+ for UI) and priority sparingly.
4. Loud events need ducking only if they mask others; otherwise leave the compressor to do it.
5. New region/mood: add a `SPECS` entry (key = mood name), an ambience bed, and extend `REGION_IDS`/`update()` targets.
6. Verify (below). Listen on a real device if possible: SwiftShader/headless has no audio output, so test by structure.

### Mood palette (keep identity)

forest = major pentatonic, 64-84 bpm, plucks and soft pads; plains = brighter major, bounce drums; valley = lydian bells; swamp = dorian low drones, sparse; castle = harmonic minor, 96 bpm;
boss = driving percussion + minor; dead/victory = stingers/pads. New moods pick a scale/tempo not already used by a neighbour region.

## Verify by

- Headless Playwright with `--autoplay-policy=no-user-gesture-required`: after a click, `new AudioContext` state `running`; `__game.audio` internals are private, so assert on structure:
  emit `bus.emit('player:attack', {kind:'light'})` 200 times in a second and confirm no exceptions and (via `performance.memory`/node counts) no unbounded growth.
- Pause/resume 20 times: no stacked music (only one active Track per key), ambience level follows region.
- Volume settings: `saveSettings({ sfxVolume: 0 })` silences SFX within 0.2 s (`setTargetAtTime`), master 0 silences everything.
- No `AudioContext was not allowed to start` console warning before the first click (nothing creates the context early).
- Long-session check: 10 minutes of fighting, node count in the graph stays flat (voices disconnect).

## Optional add-on: generated audio files (fal.ai)

The project default stays procedural. Only if the user explicitly wants recorded-style assets (voice lines, a theme): the cloud sessions where this is built have a proxy that injects credentials for
`api.fal.ai`; never put keys in code, chat or files. Guardrails: generate offline into a new `assets-src/` subfolder with a manifest (prompt, model, date, seed, licence/terms); keep `<= 100 KB` per SFX and loop
seamlessly (test the seam in-engine); load through a small `decodeAudioData` loader on the existing buses (new `AudioBufferSourceNode` voices must count against `MAX_VOICES` and disconnect on `ended`);
keep a procedural fallback when decoding fails; no voices imitating real people; fictional characters only; do not ship anything whose terms you have not recorded. Prefer extending the synth first.
