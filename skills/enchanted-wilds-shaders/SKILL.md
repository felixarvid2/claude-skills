---
name: enchanted-wilds-shaders
description: GLSL in The Enchanted Wilds through Three.js 0.180 WebGLRenderer - ShaderMaterial and MeshStandardMaterial.onBeforeCompile for wind sway, stylised water, terrain splat, sky dome, glowing foliage and particles; shared time uniform, customProgramCacheKey, fog/lighting chunks, NaN-safe maths and shader-compile pitfalls. Use when writing or changing a shader, adding a surface effect (dissolve, rim light, emissive pulse), debugging a black/pink mesh or a material that shows the wrong program, or adding animation to scenery.
---

# Shaders (Enchanted Wilds)

The game renders with `WebGLRenderer` (not WebGPU): GLSL `ShaderMaterial` and `onBeforeCompile` patches work. Prefer patching a
lit `MeshStandardMaterial` (keeps shadows, fog, tone mapping, hemisphere light) over a hand-written `ShaderMaterial`; write a full
`ShaderMaterial` only for unlit/special surfaces (sky, water, additive effects).

## What already exists (reuse before writing new)

| Where | Technique | Notes |
|---|---|---|
| `src/world/regions/common.ts` `timeU`, `pxU` | shared uniform objects `{value}` | one clock for all animated materials, advanced in `regions/index.ts` update. Assign the **object** (`shader.uniforms.uTime = timeU`), never copy `.value` |
| `foliageMaterial(opts)` | vertex wind sway (`hh*hh` bend weight by height, phase from instance position), per-vertex tint mask `aTint`, emissive glow `aGlow` with pulse | cached by options; `customProgramCacheKey` encodes every option |
| `src/world/TerrainMesh.ts` | `onBeforeCompile` terrain: world-space value-noise colour variation, baked splat texture `uSplat` (dirt/cobble/flagstone), pebbles | key `terrain_v1`; splat is a `DataTexture` baked once |
| `src/world/regions/water.ts` | `ShaderMaterial` with baked depth map `uDepth`, shoreline foam, shallow/deep tint, sun glint, fog (`THREE.UniformsLib.fog`) | `waterUniforms` shared sun/sky vectors |
| `src/world/Environment.ts` | sky dome `ShaderMaterial` (BackSide, `depthWrite:false`, `fog:false`, `renderOrder -100`, follows camera) | uniforms updated from the region mood |
| `src/world/regions/common.ts` `glowPoints`, `Motes` | point sprites sized by `pxU` (framebuffer px per metre) | additive fireflies/dust |

## Patching a built-in material (the standard recipe)

```ts
const mat = new THREE.MeshStandardMaterial({ vertexColors: true, flatShading: true });
mat.onBeforeCompile = (shader) => {
  shader.uniforms.uTime = timeU;                                  // shared object
  shader.vertexShader = shader.vertexShader
    .replace('#include <common>', '#include <common>\nuniform float uTime;')
    .replace('#include <begin_vertex>', `#include <begin_vertex>
      transformed.x += sin(uTime * 1.4 + position.y) * 0.02 * max(position.y, 0.0);`);
};
mat.customProgramCacheKey = () => 'my_sway_v1';                   // unique per distinct patch
```

Rules:
1. Replace chunk names that exist in three r180 (`#include <begin_vertex>`, `<common>`, `<color_fragment>`, `<emissivemap_fragment>`, `<fog_fragment>`). A silent
   `.replace` miss changes nothing: assert in dev with `console.assert(shader.vertexShader.includes('uTime'))`.
2. **Always set `customProgramCacheKey`** when the patch text varies with options (wind strength baked into the string). Same key = shared program;
   missing/duplicated keys give materials the wrong shader.
3. Bake constants into the string only for rarely-changing values; otherwise make a uniform. A new string = a new program compile (hitch).
4. Instanced meshes: use `#ifdef USE_INSTANCING` and `instanceMatrix[3].xyz` for per-instance phase (see `foliageMaterial`), not `gl_InstanceID`.
5. Do not mutate `mat.onBeforeCompile` after first render without `mat.needsUpdate = true`; never patch every material every frame (recompile storm).
6. Vertex colours: if `vertexColors:true` the geometry must have a `color` attribute or the mesh renders black (see `Builder`).

## ShaderMaterial checklist

- Fog: `fog: true` + `THREE.UniformsLib.fog` merged + `#include <fog_pars_vertex/fragment>`, `<fog_vertex>`, `<fog_fragment>`. Without it, distant water/effects ignore the mood fog and look pasted on.
- Colour space: output through `#include <colorspace_fragment>` / `<tonemapping_fragment>` for lit-style shaders; additive effects and the sky are authored in display-ish space deliberately (check against neighbours in a screenshot).
- Transparent: `transparent:true, depthWrite:false`, set `renderOrder` for sorting (sky -100, water after opaque).
- Time: take it from `timeU` (game time, pauses with the game), never `performance.now()` inside shaders.
- Precision: world-space noise with large coordinates (+-420 m) loses precision in `mediump`; keep `highp` (three default) and subtract an origin or scale before `fract`.

## NaN / correctness (a single NaN fragment can blank pixels)

- `pow(x, y)` needs `x > 0`: write `pow(max(x, 1e-4), y)` (or `x*x`).
- `normalize(v)` of a possibly-zero vector: `normalize(v + vec3(1e-5))`.
- `smoothstep(e0, e1, x)` is undefined if `e0 >= e1`: keep edges ordered.
- Do not branch on texture reads for derivatives; avoid `discard` in hot materials (use alpha).
- Keep trig of huge arguments out: wrap time with `mod(uTime, 628.318)` for long sessions if sway starts to jitter.

## Adding a surface effect (procedure)

1. Decide the owner: scenery -> `foliageMaterial` option (add the option, include it in the cache key and the matCache JSON key); a one-off prop -> its own material in the prop builder;
   a screen-space/sky effect -> `Environment.ts`.
2. Write the GLSL in a template string with the `/* glsl */` tag; use the shared noise block style from `water.ts` (`h21`, `vn`, `fbm2`) instead of textures.
3. Add the uniform to a shared object if more than one material needs it (like `timeU`).
4. Test at 'low' quality and in a screenshot at distance (fog) and close (aliasing). Look for banding in dark regions (swamp).
5. Check `renderer.info.programs?.length` before/after: one new program per variant, not per mesh.

## Verify by

- Console has no `THREE.WebGLProgram: Shader Error`; run once with `renderer.debug.checkShaderErrors = true` (default) and read the log.
- `renderer.info.programs.length` is stable after 60 s of play (no recompile loop).
- Two materials with different options do not look identical (cache key bug) and animation stops when the game pauses (uses `timeU`).
- Screenshot unlit/lit: shadows and fog still apply to patched meshes.

References: `references/glsl-recipes.md` (sway, dissolve, rim, scrolling, emissive pulse, fog-safe additive).
