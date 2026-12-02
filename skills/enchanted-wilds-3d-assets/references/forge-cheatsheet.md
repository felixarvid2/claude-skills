# img2threejs forge cheatsheet (as used in this repo)

Source of truth: `tools/img2threejs/SKILL.md` and `tools/img2threejs/grimoire/scripts.md` (the submodule; v2.0.x at the time of writing). All scripts are Python 3.10+ stdlib. Non-zero exit = a gate failed:
read the printed reasons. Scripts never score visuals: the agent's own vision on the comparison sheet does.

## The state gate (mandatory when running the full loop)

```bash
cd tools/img2threejs                                   # forge/... paths are relative to the skill root
python3 forge/state.py init --state ../../assets-src/<id>/.img2threejs/state.json --reference ../../assets-src/<id>/reference.png --profile generic   # or character
python3 forge/next.py   --state ../../assets-src/<id>/.img2threejs/state.json ../../assets-src/<id>/object-sculpt-spec.json   # ALWAYS first at start/resume/before every correction
python3 forge/state.py mark <step-id> --state <state.json> --evidence <path>        # --status skipped --reason "..." only if truly N/A
```
Profiles: `generic` (props, weapons, chests) and `character` (humanoids; adds landmark/likeness contracts). Exit 3 / `status=stopped` from `next.py` is a hard stop: report it. Defaults: 3 corrections per pass, 6 total.
(The repo's own `scripts/assets/author_specs.py` automates stages 1-5 for its four assets; use the state gate when you do manual review loops.)

## Commands by stage

| Stage | Command |
|---|---|
| probe image | `python3 forge/stage1_intake/probe_image.py <img>` |
| detail inventory (detailed subjects) | `python3 forge/stage1_intake/build_detail_inventory.py <img> --mode grid-3x3 --out-dir <dir> --out di.json` |
| assessment | `python3 forge/stage2_spec/new_pre_spec_assessment.py "Name" --image <img> --complexity <level> --out assessment.json` |
| spec | `python3 forge/stage2_spec/new_sculpt_spec.py "Name" --image <img> --assessment assessment.json --out spec.json [--character]` |
| material evidence | `python3 forge/stage1_intake/extract_pbr_evidence.py <crop> --out-dir <dir> --material-id <id> --target-threshold 0.7 [--spec spec.json --in-place]` |
| validate | `python3 forge/stage2_spec/validate_sculpt_spec.py spec.json [--json] [--strict-quality]` |
| pass status | `python3 forge/stage3_build/orchestrate_passes.py status spec.json` / `check ... --pass-id <p>` / `sync ... --in-place` |
| generate | `python3 forge/stage3_build/generate_threejs_factory.py spec.json --out src/assets/generated/<id>.ts [--force] [--blocked-report path]` |
| render diagnostics | `python3 forge/stage4_review/diagnose_render.py ...`, `diagnose_render_multi_angle.py ...` (read `grimoire/review/gates_reference.md` first) |
| comparison sheet | `python3 forge/stage4_review/make_comparison_sheet.py --reference <img> --render <shot> --out cmp.png --json` |
| record review | `python3 forge/stage4_review/append_review.py spec.json --pass-id <p> --fidelity <0-1> --action <continue\|refine-spec\|refine-code\|request-input\|stop> --summary "..." --render-screenshot <shot> --comparison-image cmp.png --ai-vision-score <0-1> --layer-scores-json '{...}' --feature-reviews-json f.json --in-place` |
| coverage before "done" | `python3 forge/stage4_review/check_part_coverage.py --spec spec.json --manifest parts.json` |

Ordered passes: blockout -> structural-pass -> form-refinement -> material-pass -> lighting-pass -> interaction-pass -> optimization-pass. A pass unlocks after the previous one has a `continue` review with a render,
comparison sheet and AI-vision score >= 0.7 and every critical feature above its threshold.

## Spec fields the game depends on

- `coordinateFrame` `front: +Z`, `up: +Y`, `scaleReference` in metres.
- `animationAnchors`, `sockets` (weapon grip, lid hinge, hand socket): hand-refined factories re-create the same sockets.
- `gameIntegration.factory`: repo-relative path of the hand-refined factory (checked by `validate-assets.mjs`).
- `performanceBudget.targetTriangles`: tessellation tier (<= 6k low, <= 60k standard, else hero); use `geometryDescriptor.decimate` per component when a tier is not precise enough.

## Troubleshooting

| Problem | Fix |
|---|---|
| `BLOCKED.json` after generate | spec failed strict-quality: add macro/meso/micro depth, local overrides, repetition systems, non-generic feature targets (see `grimoire/intake/quality_contract.md`) |
| model rotated/mirrored in game | spec frame: front +Z, left +X; check `-l/-r` pairs are reflections (`validate_chirality`) |
| everything floats/sinks | pivot not at the feet: set root pivot, then re-check `Box3.min.y` |
| strict validate passes, hand model differs | expected: the hand file is the runtime truth; update the spec if the change is a decision worth keeping |
| `validate-assets.mjs` cannot find submodule | `git submodule update --init tools/img2threejs` |
| reference confidence < 0.7 for a material crop | widen the crop (the authoring script retries up to 4 times) or choose a flatter region |
| single image hides back/sides | state the limitation in `assumptions`; request more views; never fake confidence |
