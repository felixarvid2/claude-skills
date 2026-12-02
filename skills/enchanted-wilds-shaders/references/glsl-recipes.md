# GLSL recipes for onBeforeCompile / ShaderMaterial

Each snippet assumes the patch pattern from `SKILL.md` and three r180 chunk names. `uTime` is the shared `timeU`.

## 1. Wind sway weighted by height (already in `foliageMaterial`)

```glsl
float hh = max(position.y, 0.0);            // 0 at the root, grows up the plant
float ph = uTime * FREQ + ip.x * 0.23 + ip.z * 0.31;   // ip = instanceMatrix[3].xyz: per-instance phase
float s1 = sin(ph) + 0.5 * sin(ph * 2.3 + 1.7);
transformed.x += s1 * hh * hh * WIND;
transformed.z += cos(ph * 0.9 + 0.5) * hh * hh * WIND * 0.7;
```
Quadratic weight keeps roots planted. Typical `WIND`: grass 0.002-0.01, trees 0.0009, cloth/banners 0.025.

## 2. Dissolve with glowing edge (spawn/despawn, enemy death, barrier shatter)

```glsl
// fragment, after <color_fragment>; uDissolve 0..1, uEdgeCol vec3
float n = fbm2(vWorld.xz * 1.7 + vWorld.y);          // any smooth noise in 0..1
float edge = smoothstep(uDissolve, uDissolve + 0.06, n);
if (n < uDissolve) discard;                           // acceptable on a few dying meshes
diffuseColor.rgb = mix(uEdgeCol * 2.0, diffuseColor.rgb, edge);
```
Use `alphaTest`/transparent when many meshes dissolve at once on mobile. Drive `uDissolve` with a tween, not `Math.random`.

## 3. Fresnel rim for silhouettes (hit flash, enchanted gear, interactables)

```glsl
// fragment, after <normal_fragment_maps>
float rim = pow(1.0 - clamp(dot(normalize(normal), normalize(vViewPosition)), 0.0, 1.0), 2.5);
totalEmissiveRadiance += uRimCol * rim * uRimAmt;     // in <emissivemap_fragment> replacement
```
`normal` is view space and `vViewPosition` is the vector to the camera in the standard material: they are in the same space (do not mix with a
world-space normal). Keep `uRimAmt` below 1 so tone mapping does not clip.

## 4. Emissive pulse (runes, crystals, lantern windows)

```glsl
totalEmissiveRadiance += diffuseColor.rgb * vGlow * (1.0 + 0.3 * sin(uTime * 1.7 + vGlow * 30.0));
```
`vGlow` is the per-vertex `aGlow` written by `Builder.glowNext`; different glow values give different phases for free.

## 5. Scrolling texture/noise (water, waterfalls, magic barriers)

Frame-rate independent because it uses accumulated time: `vec2 uv = vUv + vec2(0.0, -uTime * SPEED);` For waterfalls use two layers
at different speeds/scales and `fbm2`; foam where `uDepth` is shallow (see `water.ts`).

## 6. Fog-safe additive effect

```glsl
// ShaderMaterial, fog: true, uniforms merged with THREE.UniformsLib.fog
#include <fog_pars_fragment>
void main(){
  vec4 col = vec4(effectColor, alpha);
  gl_FragColor = col;
  #include <fog_fragment>                 // additive effects should fade with distance too
}
```
For `AdditiveBlending` fog darkens toward the fog colour rather than adding: keep effects subtle at distance or set `fog:false` for sky-like things.

## 7. Soft world-space value noise helper (shared style)

```glsl
float h21(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p){ vec2 i = floor(p), f = fract(p); f = f*f*(3.0-2.0*f);
  return mix(mix(h21(i), h21(i+vec2(1,0)), f.x), mix(h21(i+vec2(0,1)), h21(i+vec2(1,1)), f.x), f.y); }
float fbm2(vec2 p){ return vn(p)*0.55 + vn(p*2.07+3.1)*0.3 + vn(p*4.3+7.7)*0.15; }
```
Same helper block as `water.ts`/`TerrainMesh.ts`; copy it as a string constant rather than adding a texture.

## 8. Terrain splat extension (new ground type)

`TerrainMesh.ts` bakes `uSplat` (R dirt, G cobble, B flagstone) from `bakeSplat()`. To add a type: add a channel (A) to the baked texture, sample it
in the same `onBeforeCompile` block, and mix after flagstone. Bump the cache key (`terrain_v2`). The map is `(w + 420.0) / 840.0` in world XZ:
anything outside +-420 m clamps.

## Debugging recipes

- Black mesh: missing `color` attribute with `vertexColors`, no lights in a unit test scene, or NaN. Output `gl_FragColor = vec4(1,0,1,1)` to check the shader runs.
- Pink/magenta mesh: shader compile error; read the console `THREE.WebGLProgram` block (line numbers are for the final program, not your snippet).
- Effect shows on every material using the cache key: you reused `customProgramCacheKey`.
- Works in the browser, not in headless: SwiftShader is stricter about `precision`/loops with non-constant bounds; use constant loop bounds.
