import * as THREE from 'three';

// Рассеянный свет даёт полусфера (одинаково для всех материалов), карта окружения — только блики;
// в наших нормалях B-канал занят шероховатостью, поэтому Z восстанавливаем.
const SC = THREE.ShaderChunk;
SC.lights_fragment_maps = SC.lights_fragment_maps.replace('irradiance += getIBLIrradiance( geometryNormal );', '');
SC.lights_fragment_begin = SC.lights_fragment_begin.replace('vec3 radiance = getIndirectLightRadiance( reflect( - geometryViewDir, radianceNormal ), radianceNormal, material.roughness );', 'vec3 radiance = vec3( 0.0 );');
SC.normal_fragment_maps = SC.normal_fragment_maps.replace('mapN.xy *= normalScale;', 'mapN.z = sqrt(max(1. - dot(mapN.xy, mapN.xy), .02)); mapN.xy *= normalScale;');

/** Сколько проб на пиксель у мягкой тени: больше — ровнее край. Действует на материалы, собранные после вызова. */
const SH0 = SC.shadowmap_pars_fragment; let shN = 5;
export function shadowSamples(n) { shN = n; SC.shadowmap_pars_fragment = n === 5 ? SH0 : SH0.replace(/shadow = \(\s*texture\([\s\S]*?\) \* 0\.2;/, `shadow = 0.; for (int i = 0; i < ${n}; i++) shadow += texture(shadowMap, vec3(shadowCoord.xy + vogelDiskSample(i, ${n}, phi) * radius, shadowCoord.z)); shadow /= ${n}.;`); }

/** Общие юниформы всех материалов: ветер, солнце, туман, каустика. Меняются при смене зала. */
export const U = {
  uTime: { value: 0 },
  uWind: { value: new THREE.Vector4(.8, .6, .35, 1) },          // направление xz, сила, частота
  uSunDir: { value: new THREE.Vector3(.4, .8, .3) },
  uSunCol: { value: new THREE.Color(1, 1, 1) },
  uFogCol: { value: new THREE.Color(.6, .7, .8) },
  uFogSun: { value: new THREE.Color(1, .9, .7) },
  uFogP: { value: new THREE.Vector4(.004, .05, 0, 1) },          // плотность, спад по высоте, базовая высота, максимум
  uCaus: { value: new THREE.Vector4(0, 0, .25, 0) },             // сила, уровень воды, масштаб, –
  uPlayer: { value: new THREE.Vector3(0, -99, 0) },
  uNoise: { value: null },
};

export const FOG_PARS = /* glsl */`
uniform vec3 uFogCol, uFogSun, uSunDir; uniform vec4 uFogP;
vec3 applyFog(vec3 col, vec3 wp){
  vec3 r = wp - cameraPosition; float d = length(r); r /= max(d, 1e-4);
  float k = uFogP.y * r.y, h = exp(-uFogP.y * max(cameraPosition.y - uFogP.z, -20.));
  float od = abs(k) > 1e-4 ? (1. - exp(-k * d)) / k : d;
  float f = min(1. - exp(-uFogP.x * h * max(od, 0.)), uFogP.w);
  float s = pow(max(dot(r, uSunDir), 0.), 6.);
  return mix(col, mix(uFogCol, uFogSun, s), f);
}`;

const WIND = {
  // карточки травы: вес = uv.y
  grass: `float gw = uv.y * uv.y * aSway; float gp = dot(wp4.xz, uWind.xy) * .35 - uTime * 1.7 * uWind.w;
    float gust = sin(gp) * .6 + sin(gp * 2.7 + wp4.x * .9) * .3 + .35;
    wp4.xz += uWind.xy * gust * uWind.z * gw * .55; wp4.y -= abs(gust) * uWind.z * gw * .10;
    vec2 gd = wp4.xz - uPlayer.xz; float gl = length(gd); float gk = smoothstep(1.3, .1, gl) * step(abs(wp4.y - uPlayer.y - .4), 1.6) * uv.y;
    wp4.xz += gd / max(gl, .05) * gk * .45; wp4.y -= gk * .25;`,
  // деревья: aWind.x — качание ветки, aWind.y — дрожание листа
  tree: `float tp = dot(wp4.xz, vec2(.13, .17));
    float sw = sin(uTime * .9 * uWind.w + tp) * .6 + sin(uTime * 1.9 * uWind.w + tp * 2.3) * .4;
    wp4.xz += uWind.xy * sw * uWind.z * aWind.x * .38;
    float fl = sin(uTime * 5.3 * uWind.w + wp4.x * 3.1 + wp4.y * 2.3 + aWind.y * 17.) ;
    wp4.xyz += vec3(fl, fl * .6, -fl) * uWind.z * aWind.x * step(.001, aWind.y) * .055;`,
  // подвижные в воде: водоросли, веера
  water: `float ww = uv.y * uv.y * aSway; float wq = uTime * .8 + dot(wp4.xz, vec2(.35, .28));
    wp4.x += sin(wq + uv.y * 2.6) * .32 * ww; wp4.z += cos(wq * .8 + uv.y * 2.1) * .24 * ww;`,
};

/**
 * Дополняет стандартный материал three.js: мировой туман, ветер, просвет листвы, мех, каустика.
 * o: { wind, foliage (0..1 просвет), cut (alpha-test, размер текстуры), fuzz, caus, id, uni, vPars, vBody, fPars, fColor, fRough, fEnd, noFog }
 */
export function patch(m, o = {}) {
  const uni = o.uni || {};
  m.onBeforeCompile = s => {
    Object.assign(s.uniforms, U, uni);
    let v = s.vertexShader, f = s.fragmentShader;
    v = v.replace('#include <common>', `#include <common>
varying vec3 vWPos; uniform float uTime; uniform vec4 uWind; uniform vec3 uPlayer;
${o.wind === 'tree' ? 'attribute vec2 aWind;' : ''}${o.wind === 'grass' || o.wind === 'water' ? 'attribute float aSway;' : ''}
${o.vPars || ''}`);
    if (o.vPre) v = v.replace('#include <begin_vertex>', `#include <begin_vertex>\n${o.vPre}`);
    v = v.replace('#include <project_vertex>', `
vec4 wp4 = vec4(transformed, 1.);
#ifdef USE_BATCHING
 wp4 = batchingMatrix * wp4;
#endif
#ifdef USE_INSTANCING
 wp4 = instanceMatrix * wp4;
#endif
wp4 = modelMatrix * wp4;
${WIND[o.wind] || ''}
${o.vBody || ''}
vWPos = wp4.xyz;
vec4 mvPosition = viewMatrix * wp4;
gl_Position = projectionMatrix * mvPosition;`);
    v = v.replace('#include <worldpos_vertex>', `#include <worldpos_vertex>
#if defined( USE_ENVMAP ) || defined( DISTANCE ) || defined ( USE_SHADOWMAP ) || defined ( USE_TRANSMISSION ) || NUM_SPOT_LIGHT_COORDS > 0
 worldPosition = wp4;
#endif`);
    f = f.replace('#include <common>', `#include <common>
varying vec3 vWPos; uniform float uTime; ${o.noFog ? 'uniform vec3 uSunDir;' : FOG_PARS}
${o.caus ? 'uniform vec4 uCaus; uniform sampler2D uNoise;' : ''}
${o.fPars || ''}`);
    if (o.fColor) f = f.replace('#include <color_fragment>', `#include <color_fragment>\n${o.fColor}`);
    if (o.fRough) f = f.replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>\n${o.fRough}`);
    if (o.fNormal) f = f.replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>\n${o.fNormal}`);
    if (o.cut) {
      f = f.replace('#include <alphatest_fragment>', `
{ vec2 tx = vMapUv * ${o.cut.toFixed(1)}; vec2 dx_ = dFdx(tx), dy_ = dFdy(tx);
  float mip_ = max(0., .5 * log2(max(dot(dx_, dx_), dot(dy_, dy_)))); diffuseColor.a *= 1. + mip_ * .11;
  #ifdef ALPHA_TO_COVERAGE
   diffuseColor.a = clamp((diffuseColor.a - .42) / max(fwidth(diffuseColor.a), .0001) + .5, 0., 1.); if (diffuseColor.a <= 0.02) discard;
  #else
   if (diffuseColor.a < .42) discard; diffuseColor.a = 1.;
  #endif
}`);
    }
    if (o.foliage !== undefined) {
      if (!m.normalMap) f = f.replace('#include <normal_fragment_begin>', 'float faceDirection = 1.; vec3 normal = normalize(vNormal); vec3 nonPerturbedNormal = normal;');
      f = f.replace('#include <lights_fragment_begin>', `#include <lights_fragment_begin>
#if NUM_DIR_LIGHTS > 0
 { float bl_ = saturate(.5 - .5 * dot(normal, directLight.direction)); float vb_ = pow(saturate(dot(-normalize(vViewPosition), directLight.direction)), 4.);
   reflectedLight.directDiffuse += directLight.color * diffuseColor.rgb * vec3(1.05, 1.15, .55) * (bl_ * .22 + vb_ * .55) * ${(+o.foliage).toFixed(2)}; }
#endif`);
    }
    if (o.fuzz) {
      f = f.replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
 { float rim_ = pow(1. - saturate(dot(normalize(vViewPosition), normal)), 3.);
   reflectedLight.indirectDiffuse *= 1. + rim_ * ${o.fuzz.toFixed(2)} * 1.6;
   #if NUM_DIR_LIGHTS > 0
    reflectedLight.directDiffuse += directLight.color * diffuseColor.rgb * rim_ * ${o.fuzz.toFixed(2)} * (.25 + .75 * saturate(dot(normal, directLight.direction) + .35)) * .5;
   #endif
 }`);
    }
    if (o.caus) {
      f = f.replace('#include <lights_fragment_end>', `#include <lights_fragment_end>
 if (uCaus.x > 0. && vWPos.y < uCaus.y) { vec2 cp = vWPos.xz * uCaus.z * .16 + vWPos.y * .02;
   float c1 = texture2D(uNoise, cp + uTime * vec2(.012, .009)).b, c2 = texture2D(uNoise, cp * 1.31 - uTime * vec2(.010, .013)).b;
   float cc = pow(saturate(1. - min(c1, c2) * 2.6), 5.); vec3 nw_ = inverseTransformDirection(normal, viewMatrix);
   reflectedLight.directDiffuse *= .72 + cc * uCaus.x * saturate(nw_.y + .2); }`);
    }
    if (o.fEnd) f = f.replace('#include <opaque_fragment>', `${o.fEnd}\n#include <opaque_fragment>`);
    f = f.replace('#include <opaque_fragment>', `#include <opaque_fragment>${o.noFog ? '' : '\n gl_FragColor.rgb = applyFog(gl_FragColor.rgb, vWPos);'}\n if (any(isnan(gl_FragColor.rgb)) || any(isinf(gl_FragColor.rgb))) gl_FragColor.rgb = vec3(0.);`);
    f = f.replace('#include <fog_fragment>', '');
    s.vertexShader = v; s.fragmentShader = f;
  };
  const key = [o.wind, o.foliage, o.cut, o.fuzz, o.caus, o.noFog, o.id, m.type].join('|');
  m.customProgramCacheKey = () => key + shN;
  m.fog = false;
  return m;
}

/** Собственный ShaderMaterial с общими юниформами и туманом. */
export function shader({ uni = {}, vert, frag, ...rest }) {
  return new THREE.ShaderMaterial({ uniforms: Object.assign({}, uni, U), vertexShader: vert, fragmentShader: `${frag.includes('applyFog') ? FOG_PARS : ''}\n${frag}`, ...rest });
}
