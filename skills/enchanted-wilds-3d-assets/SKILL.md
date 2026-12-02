---
name: enchanted-wilds-3d-assets
description: Producing 3D models for The Enchanted Wilds with the img2threejs pipeline (tools/img2threejs submodule) - reference image, pre-spec assessment, ObjectSculptSpec in assets-src/<asset>/, emitted blockout factory in src/assets/generated/, hand-refined runtime factory in src/assets/models/, model conventions (metres, feet origin, +Z forward, left = +X), rig/pose/socket contract, validation scripts and review captures. Optional Meshy text/image-to-3D as an add-on with guardrails. Use when adding or changing a character, weapon, chest, prop or enemy model, running the forge scripts, or deciding how to source a new asset.
---

# 3D assets (Enchanted Wilds)

Default pipeline: **reference image -> img2threejs spec -> generated blockout factory -> hand-refined procedural factory used by the game.** No GLB/FBX in the runtime; no assets are generated
at runtime (brief section 9). The submodule is a code-only reconstruction tool: it makes procedural Three.js code, not meshes. Say honestly when a result is approximate or stylised, and do not claim an
img2threejs feature you did not verify in `tools/img2threejs/SKILL.md`, `grimoire/scripts.md` or `docs/`.

## Layout

| Path | Contents |
|---|---|
| `assets-src/<id>/reference.png` | reference crop or labelled concept sketch (`scripts/assets/make_references.py` cuts `docs/reference/inventory_ui.png`; no chest/villager art exists so those are flat sketches) |
| `assets-src/<id>/pre-spec-assessment.json`, `object-sculpt-spec.json`, `evidence/`, `materials/`, `pbr/`, `review/` | forge outputs; the spec is the source of truth (components, materials, pivots, sockets, `gameIntegration.factory`) |
| `src/assets/generated/<id>.ts` | emitted blockout factory (`createHeroAdventurerModel`, `createGlowingSwordModel`, `createTreasureChestModel`, `createVillagerModel`); never hand-edit: regenerate |
| `src/assets/models/*.ts` | hand-refined runtime models: `player.ts`, `npc.ts`, `weapons.ts`, `chest.ts`, `pickup.ts`, `rig.ts` (shared joint hierarchy), `types.ts` (`CharacterModel`, `CharacterPose`) |
| `src/enemies/models/*.ts` | enemy and boss rigs (own `Rig` type in `shared.ts`) |
| `scripts/assets/` | `assets_def.py` (component/material data per asset), `author_specs.py`, `spec_lib.py`, `make_references.py`, `generate.sh`, `validate-assets.mjs` (check current code: it is newly added) |
| `viewer-debug.html/.ts` (repo root) | turntable viewer that imports generated and hand-refined factories side by side for review shots |

## Step by step (commands from the repo root; verified against `tools/img2threejs`)

0. `git submodule update --init tools/img2threejs` (needs Python >= 3.10 and Node >= 18; forge is pure stdlib). Read `tools/img2threejs/SKILL.md` (router) and the grimoire file a stage names **when you reach it**.
1. **Reference**: put `assets-src/<id>/reference.png` (an original image or a crop of `docs/reference/`; see 2d-assets for originality rules). Probe: `python3 tools/img2threejs/forge/stage1_intake/probe_image.py <img>`.
2. **Analyse the image by eye first** (the pipeline's rule): macro -> meso -> micro parts, materials in PBR terms, identity-defining features, what a single view hides. Choose complexity.
3. **Assessment**: `python3 tools/img2threejs/forge/stage2_spec/new_pre_spec_assessment.py "<Name>" --image <img> --complexity <simple|moderate|complex|ultra-complex> --out assets-src/<id>/pre-spec-assessment.json --force`.
4. **Spec**: `python3 tools/img2threejs/forge/stage2_spec/new_sculpt_spec.py "<Name>" --image <img> --assessment <assessment> --out assets-src/<id>/object-sculpt-spec.json [--character]`. Then fill components,
   materials, sockets (`gameIntegration`) either by editing the JSON or, as the repo does, in `scripts/assets/assets_def.py` + `python3 scripts/assets/author_specs.py <id>` (regenerates the spec, extracts per-material PBR
   evidence from reference crops with `forge/stage1_intake/extract_pbr_evidence.py --spec ... --in-place`, ends with strict validation).
5. **Validate**: `python3 tools/img2threejs/forge/stage2_spec/validate_sculpt_spec.py <spec>` then `--strict-quality`. Strict failures mean the spec is too shallow: fix the spec, never fake a factory.
6. **Generate**: `bash scripts/assets/generate.sh` (= validate + strict + `forge/stage3_build/generate_threejs_factory.py <spec> --out src/assets/generated/<id>.ts --force --blocked-report assets-src/<id>/BLOCKED.json`).
   A `BLOCKED.json` means the gate refused; refine the spec. `npm run assets:generate` is the same script. The generator emits only the current unlocked build pass.
7. **Review loop** (per `grimoire/review/*`): render the factory (`viewer-debug.html`), capture front/three-quarter/side/back, compare with the reference (`forge/stage4_review/make_comparison_sheet.py --reference <img> --render <shot> --out cmp.png`),
   run `diagnose_render.py` / `diagnose_render_multi_angle.py`, record with `append_review.py ... --in-place`, `orchestrate_passes.py sync`. Max 3 correction loops per pass, 6 total (`forge/next.py` enforces; hard stop = report).
   Scripts enforce structure; **you** judge the visual score from the comparison sheet.
8. **Hand-refine** in `src/assets/models/<name>.ts`: keep the spec's proportions, palette and sockets, but build the runtime joint hierarchy (`rig.ts`), procedural animation and game details (hats, expression, coin hoard...). Header comment states provenance
   (spec path + generated file + what was hand-written). Carry valid refinements back into the spec so regeneration does not lose decisions.
9. **Validate and wire**: `npm run assets:validate` (reference, assessment, strict spec, generated factory, hand-refined factory named in `gameIntegration.factory`), `npm run typecheck`, then check in game (below).

## Runtime model contract (all factories)

- 1 unit = 1 m; origin at the feet, centred; **forward +Z** (`rotation.y = atan2(dx, dz)`); the character's LEFT is +X, RIGHT is -X; Y up. Check with a bounding box: `new THREE.Box3().setFromObject(root)` has `min.y ~ 0`.
- Share geometry/materials through module caches (`cachedGeo`, `mat()` helpers in `rig.ts`); `castShadow` on silhouette meshes; name important nodes; dispose via `disposeObject` (`src/core/Engine.ts`) when removing.
- `CharacterModel` (`src/assets/models/types.ts`): `root`, `handSocket` (right hand, blade along +Y), `update(pose, dt)` with `CharacterPose {action, actionT, speed, time, grounded, vy}`, `setWeapon(id)`, `setArmor?`, `flash?`.
  `CharacterAction` names: idle, move, jump, fall, attack1-3, heavy, charge, cast, dodge, whirlwind, hurt, dead, interact, talk. A new action needs a pose in the model **and** a `Player.setAction` caller.
- Hero height ~1.85 m with hair; NPCs from `NpcDef.look` (robe/accent/hair/skin/hat/beard/apron) via `npc.ts`; armour looks keyed by item id (`ARMOR_LOOKS` in `player.ts`); weapons keyed by item id in `weapons.ts` (add a look when you add a weapon item).
- Collision is separate and simple: circle/box colliders in `Physics` (never mesh collision). Triangle budget guideline: hero < 25k, NPC < 12k, props < 3k; scenery goes through `Builder` merged geometry instead (art-direction skill).
- Interactive props need named parts for animation (chest `lid-hinge`, switch crystal, door leaves) and sockets for VFX anchors.

## Avoid

Primitive-only models as final art; mirrored limbs that are rotated instead of reflected (`-l/-r` pairs are mirrors); floating attachments (check `attachment_anchor.py` when unsure); models whose pivot is the centre instead of the feet;
copying reference art literally (it is direction, not an asset); hand-editing `src/assets/generated/*`.

## Optional add-on: Meshy (api.meshy.ai), only when asked

The cloud sessions have a proxy that injects credentials for `api.meshy.ai`; no key is ever needed in code, files or chat. Use only for a one-off hero prop where the procedural route is clearly worse, and only after the user agrees to the cost.
Guardrails: generate offline (never at runtime); log job id, prompt, date, terms in `assets-src/<id>/provenance.md`; download the GLB immediately (URLs expire); reject results over 15k triangles or 1 MB or with more than 2 materials;
re-pivot to feet origin, scale to metres, face +Z, strip animation; import with the three.js `GLTFLoader` (part of the `three` package, no new dependency) from a Vite-resolved URL (`new URL('./x.glb', import.meta.url)`, base is `./`);
add a hand-written collision proxy; re-colour to the region palette so it does not look foreign; keep an original-art rule (no brand/character likenesses). Do not retry paid jobs blindly: reconcile first. Never replace the hero or enemies with generated meshes.

## Verify by

- `npm run assets:validate` passes; `npm run typecheck` passes; `git status` shows spec + generated + hand file changed together.
- Viewer screenshot of the new model beside its reference (4 angles); in game: spawn/equip it, check scale next to the hero (1.85 m), facing (+Z towards movement), shadow and no z-fighting.
- `renderer.info.render.calls` change from adding one instance is <= 8 for a character, <= 3 for a prop.

References: `references/forge-cheatsheet.md` (commands by stage, state gate, troubleshooting).
