// GLSL for everything on screen.
const COMMON = `#version 300 es
precision highp float; precision highp int; precision highp sampler2D; precision highp sampler2DShadow;
layout(std140) uniform Frame { mat4 uVP; mat4 uSVP; vec4 uCam; vec4 uSun; vec4 uSunCol; vec4 uSky; vec4 uGround; vec4 uFog; vec4 uMisc; vec4 uDeep; vec4 uShallow; mat4 uIVP; };
// uCam.w time, uSun.w shadow strength, uFog.w fog density, uMisc: scroll, backdrop kind, shadow texel, deck kind
`;
const LIGHT = `#ifdef MANUAL
uniform sampler2D uShadow; // some iOS setups get hardware depth comparison wrong; this does the same blur by hand
float dark(vec2 q, float z) { vec2 u = q / uMisc.z - .5, f = fract(u); ivec2 b = ivec2(floor(u)); int m = int(1. / uMisc.z + .5) - 1; float r = 0.; for (int y = -1; y < 3; y++) for (int x = -1; x < 3; x++) { float w = (x < 0 ? 1. - f.x : x > 1 ? f.x : 1.) * (y < 0 ? 1. - f.y : y > 1 ? f.y : 1.); r += step(z, texelFetch(uShadow, clamp(b + ivec2(x, y), ivec2(0), ivec2(m)), 0).r) * w; } return r / 9.; }
#else
uniform sampler2DShadow uShadow;
float dark(vec2 q, float z) { float t = uMisc.z; return (texture(uShadow, vec3(q + vec2(-.9, -.4) * t, z)) + texture(uShadow, vec3(q + vec2(.4, -.9) * t, z)) + texture(uShadow, vec3(q + vec2(.9, .4) * t, z)) + texture(uShadow, vec3(q + vec2(-.4, .9) * t, z)) + texture(uShadow, vec3(q, z)) * 2.) / 6.; }
#endif
float shade(vec3 p, vec3 n) { vec4 s = uSVP * vec4(p + n * .07, 1.); vec3 q = s.xyz * .5 + .5; if (q.x < .0 || q.x > 1. || q.y < 0. || q.y > 1. || q.z > 1.) return 1.;
  float e = min(min(q.x, 1. - q.x), min(q.y, 1. - q.y)); return mix(1., dark(q.xy, q.z - .0006), smoothstep(0., .04, e) * uSun.w); }
vec3 fogged(vec3 c, vec3 p) { float d = max(length(p - uCam.xyz) - 34., 0.); return mix(c, uFog.rgb, 1. - exp(-pow(d * uFog.w, 1.35))); }
`;
const INST = `
layout(location=0) in vec4 aPos; layout(location=1) in vec4 aNrm; layout(location=2) in vec4 aCol; layout(location=3) in uvec4 aBone;
layout(location=4) in vec4 iA; layout(location=5) in vec4 iB; layout(location=6) in vec4 iC; layout(location=7) in vec4 iD;
uniform vec3 uCen, uExt; uniform sampler2D uBones; uniform float uSwell;
vec3 rot(vec4 q, vec3 v) { return v + 2. * cross(q.xyz, cross(q.xyz, v) + q.w * v); }
void pose(out vec3 p, out vec3 n) { p = aPos.xyz * uExt + uCen; n = aNrm.xyz;
#ifdef SKIN
  int f = int(iC.x); float k = iC.x - float(f), w = float(aBone.z) / 255.; int a = int(aBone.x) * 3, b = int(aBone.y) * 3; mat3x4 m;
  for (int i = 0; i < 3; i++) m[i] = mix(mix(texelFetch(uBones, ivec2(b + i, f), 0), texelFetch(uBones, ivec2(a + i, f), 0), w), mix(texelFetch(uBones, ivec2(b + i, f + 1), 0), texelFetch(uBones, ivec2(a + i, f + 1), 0), w), k);
  p = vec4(p, 1.) * m; n = n * mat3(m);
#endif
  p += n * uSwell; p = iA.xyz + rot(iB, p * iA.w); n = normalize(rot(iB, n)); }
`;
export const S = {
  mesh: [COMMON + INST + `out vec3 vP, vN; out vec4 vC, vM; flat out vec4 vF, vT;
void main() { pose(vP, vN); gl_Position = uVP * vec4(vP, 1.); vC = vec4(pow(aCol.rgb, vec3(2.2)), aPos.w); vM = vec4(aNrm.w, aCol.a, float(aBone.w) / 255., 0.); vF = iC; vT = iD; }`,
  COMMON + LIGHT + `in vec3 vP, vN; in vec4 vC, vM; flat in vec4 vF, vT; layout(location=0) out vec4 o; uniform vec4 uGlow;
void main() { if (uGlow.a > 0.) { o = vec4(uGlow.rgb, 1.); return; }
  if (vT.w < 1.) { vec2 d = floor(mod(gl_FragCoord.xy, 4.)); float t = fract(dot(d, vec2(.25, .0625 * 9.)) + .03); if (t >= vT.w) discard; }
  vec3 N = normalize(vN), V = normalize(uCam.xyz - vP), L = uSun.xyz, H = normalize(L + V); float nl = dot(N, L), nv = max(dot(N, V), .02), ao = vC.a, rough = clamp(vM.x, .12, 1.);
  vec3 b = mix(vC.rgb * vT.rgb, vec3(.028, .028, .034), vF.z); float met = vM.y * (1. - vF.z), sh = nl > -.12 ? shade(vP, N) : 0.;
  float dif = clamp((nl + .12) / 1.12, 0., 1.) * sh; vec3 F0 = mix(vec3(.045), b, met), F = F0 + (max(vec3(1. - rough), F0) - F0) * pow(1. - nv, 5.);
  vec3 amb = mix(uGround.rgb, uSky.rgb, N.y * .5 + .5) * ao * mix(.8, 1., ao); float a = rough * rough, a2 = a * a, nh = max(dot(N, H), 0.), dd = nh * nh * (a2 - 1.) + 1., sp = a2 / (3.14159 * dd * dd) * .25 / mix(1., max(max(nl, 0.), .1) + nv, .8);
  amb += uSunCol.rgb * .3 * nv * mix(.55, 1., ao); vec3 R = reflect(-V, N), env = mix(uGround.rgb * .8, uSky.rgb * 1.35, smoothstep(-.35, .55, R.y)); 
  vec3 c = b * (1. - met) * (amb + uSunCol.rgb * dif) + min(sp, 6.) * F0 * uSunCol.rgb * max(nl, 0.) * sh * 3.1 + env * F * ao * mix(1.1, .35, rough) + uSky.rgb * b * pow(1. - nv, 3.) * .55 * ao;
  c += b * vM.z * 3.; c = mix(c, vec3(1.25, 1.3, 1.4) * (.75 + .5 * pow(1. - nv, 2.)), vF.y); c = mix(c, vec3(1.5, .05, .035) * (.35 + ao * .75) + c * .35, clamp(vF.w, 0., 1.)); if (vF.w < 0.) c = mix(c, vec3(2.3, 1.35, .35) * (.6 + .8 * pow(1. - nv, 2.)), -vF.w);
  o = vec4(fogged(c, vP), 1.); }`],
  depth: [COMMON + INST + `void main() { vec3 p, n; pose(p, n); gl_Position = uSVP * vec4(p, 1.); }`, COMMON + `void main() {}`],
  back: [COMMON + `out vec3 vD; void main() { vec2 p = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 4. - 1.; vec4 a = uIVP * vec4(p, 1., 1.); vD = a.xyz / a.w - uCam.xyz; gl_Position = vec4(p, .99999, 1.); }`,
  COMMON + LIGHT + `in vec3 vD; out vec4 o; uniform sampler2D uNoise;
void main() { vec3 d = normalize(vD); if (d.y > -.004) { float h = max(d.y, 0.); vec3 c = mix(uFog.rgb, uSky.rgb * 1.1, smoothstep(0., .35, h)); vec2 q = d.xz / (h + .12) * .06; float cl = texture(uNoise, q + uCam.w * .0008).r * .6 + texture(uNoise, q * 2.3).g * .4; c = mix(c, vec3(1.), smoothstep(.52, .78, cl) * .6 * smoothstep(.0, .1, h)); o = vec4(c, 1.); return; }
  float t = (-34. - uCam.y) / d.y; vec3 p = uCam.xyz + d * t; p.z -= uMisc.x; float T = uCam.w, far = exp(-t * .0035);
  if (uMisc.y < .5) { // sea
    vec2 a = p.xz * .012 + vec2(T * .009, T * .014), b = p.xz * vec2(.031, .038) - vec2(T * .017, -T * .008), e = p.xz * .11 + vec2(-T * .03, T * .05); vec4 n1 = texture(uNoise, a), n2 = texture(uNoise, b), n3 = texture(uNoise, e);
    vec2 s = (n1.ba - .5) * 1.1 + (n2.ba - .5) * 1.2 + (n3.ba - .5) * .7 * far; vec3 N = normalize(vec3(s.x * .7, 1.6, s.y * .9)); float w = n1.r * .45 + n2.r * .38 + n3.r * .17, f = pow(1. - max(dot(N, -d), 0.), 4.);
    vec3 c = mix(uDeep.rgb, uShallow.rgb, smoothstep(.3, .72, w)); c = mix(c, uSky.rgb * .95, f * .55); vec3 H = normalize(uSun.xyz - d); c += uSunCol.rgb * pow(max(dot(N, H), 0.), 180.) * .8 * far; c += smoothstep(.655, .72, n3.r * .55 + n2.r * .45) * .16 * far; o = vec4(mix(uFog.rgb, c, exp(-t * uFog.w * .55)), 1.); }
  else { vec2 q = p.xz * .008; float h = texture(uNoise, q).r, h2 = texture(uNoise, q + uSun.xz * .012).r, r = texture(uNoise, p.xz * .05).g, ri = sin(p.x * .35 + p.z * .22 + h * 22.) * .5 + .5; float l = clamp(.55 + (h - h2) * 5., 0., 1.3); vec3 c = mix(uDeep.rgb, uShallow.rgb, clamp(l * .75 + r * .3 - .1 + ri * .1 * far, 0., 1.2)); o = vec4(mix(uFog.rgb, c, exp(-t * uFog.w * .45)), 1.); } }`],
  deck: [COMMON + `layout(location=0) in vec3 aP; out vec3 vP; void main() { vP = aP; gl_Position = uVP * vec4(aP, 1.); }`,
  COMMON + LIGHT + `in vec3 vP; out vec4 o; uniform sampler2D uNoise; float line(float x, float w, float a) { return 1. - smoothstep(w - a, w + a, abs(x)); }
void main() { vec2 p = vec2(vP.x, vP.z - uMisc.x); vec2 fw = fwidth(p); float ax = fw.x, az = fw.y; vec4 n = texture(uNoise, p * .035), m = texture(uNoise, p * .31), g = texture(uNoise, p * 1.7); float x = abs(p.x), k = uMisc.w;
  vec3 c = k < .5 ? vec3(.205, .207, .232) : vec3(.36, .335, .315); c *= .86 + n.r * .28; c *= .95 + (m.g - .5) * .16; c *= 1. + (g.r - .5) * .22 * exp(-az * 9.);
  float tr = exp(-pow((abs(x - 2.75) - .85) / .5, 2.)); c *= 1. - tr * .05; // worn wheel tracks
  float seam = line(mod(p.y + 6., 12.) - 6., .035, az + .01) * .28; c *= 1. - seam; float wear = smoothstep(.28, .5, m.r * .6 + g.g * .4 + .12); vec3 paint = vec3(.72, .72, .74) * (.85 + n.g * .2);
  float dash = line(p.x, .085, ax) * step(mod(p.y, 6.4), 3.1); float edge = line(x - 5.62, .1, ax); c = mix(c, paint, max(dash, edge) * wear * .92);
  if (x > 6.02) { vec3 s = k < .5 ? vec3(.33, .335, .36) : vec3(.45, .42, .39); s *= .9 + n.g * .2 + (g.r - .5) * .12 * exp(-az * 9.); s *= 1. - .3 * line(mod(p.y, 2.) - 1., .02, az + .008); s *= 1. - .22 * line(x - 7.4, .02, ax + .006); c = s; }
  float sh = shade(vP, vec3(0, 1, 0)); float ao = 1. - .3 * exp(-abs(x - 6.05) * 5.); vec3 V = normalize(uCam.xyz - vP), H = normalize(uSun.xyz + V); c = c * (uSky.rgb * .98 * ao + uSunCol.rgb * uSun.y * sh) + uSunCol.rgb * sh * pow(max(H.y, 0.), 24.) * .035 + uSky.rgb * pow(1. - V.y, 4.) * .12; o = vec4(fogged(c, vP), 1.); }`],
  gate: [COMMON + `layout(location=4) in vec4 iA; layout(location=5) in vec4 iB; out vec2 vU; out vec3 vP; flat out vec4 vB; void main() { vec2 q = vec2(gl_VertexID & 1, gl_VertexID >> 1); vU = q; vB = iB; vP = iA.xyz + vec3((q.x - .5) * iB.x, .16 + q.y * iB.y, 0.); gl_Position = uVP * vec4(vP, 1.); }`,
  COMMON + LIGHT + `in vec2 vU; in vec3 vP; flat in vec4 vB; out vec4 o; uniform sampler2D uNoise;
void main() { float bad = step(vB.z, .5), y = vU.y; vec3 hi = mix(vec3(.10, .47, .95), vec3(.86, .22, .19), bad), lo = mix(vec3(.015, .30, .88), vec3(.86, .03, .03), bad); vec3 c = mix(lo, hi, smoothstep(.0, 1., y)); float a = mix(.98, .62, smoothstep(.05, 1.05, y));
  float s = texture(uNoise, vec2(vP.x * .05 + uCam.w * .03, vP.y * .09 - uCam.w * .05)).r; c += (s - .5) * .25; float sw = fract(uCam.w * .22 + vP.x * .02); c += .14 * exp(-pow((vU.x + y * .25 - sw * 1.8 + .3) * 9., 2.)); float b = 1. - smoothstep(.0, .035, y); c = mix(c, vec3(1.5), b * .85); a = max(a, b); c += vec3(1.) * (smoothstep(.965, 1., y)) * .25;
  c = mix(c, vec3(1.7), vB.w * .55); a = mix(a, 1., vB.w * .3); c = fogged(c, vP); o = vec4(c * a, a); }`],
  sprite: [COMMON + `layout(location=0) in vec4 a0; layout(location=1) in vec4 a1; layout(location=2) in vec4 a2; layout(location=3) in vec4 a3; layout(location=4) in vec4 a4; out vec2 vU; out vec4 vC; flat out vec3 vK; uniform vec3 uRight, uUp;
// a0 position, rotation  a1 width, height, mode, additive  a2 axis, texture  a3 uv rectangle  a4 colour
void main() { vec2 q = vec2(gl_VertexID & 1, gl_VertexID >> 1) - .5; vec3 p = a0.xyz; float c = cos(a0.w), s = sin(a0.w); vec2 r = vec2(q.x * a1.x, q.y * a1.y); int m = int(a1.z);
  if (m == 0) { r = vec2(c * r.x - s * r.y, s * r.x + c * r.y); p += uRight * r.x + uUp * r.y; } else if (m == 1) { r = vec2(c * r.x - s * r.y, s * r.x + c * r.y); p += vec3(r.x, 0., -r.y); } else if (m == 2) { vec3 ax = a2.xyz, sd = normalize(cross(ax, uCam.xyz - p)); p += sd * r.x + ax * r.y; } else p += vec3(r.x, r.y, 0.);
  gl_Position = uVP * vec4(p, 1.); if (m != 1) gl_Position.z -= a2.w > .5 ? .35 : .0; vU = vec2(mix(a3.x, a3.z, q.x + .5), mix(a3.w, a3.y, q.y + .5)); vC = a4; vK = vec3(a1.w, a2.w, 0.); }`,
  COMMON + `in vec2 vU; in vec4 vC; flat in vec3 vK; out vec4 o; uniform sampler2D uFx, uGlyph; void main() { vec4 t = vK.y > .5 ? texture(uGlyph, vU) : texture(uFx, vU); if (vK.y > .5) { o = vec4(pow(t.rgb / max(t.a, .001), vec3(2.2)) * vC.rgb * t.a, t.a) * vC.a; return; } float a = t.a * vC.a; o = vec4(pow(t.rgb, vec3(1.6)) * vC.rgb * a, a * (1. - vK.x)); }`],
  ribbon: [COMMON + `layout(location=4) in vec4 iA; layout(location=5) in vec4 iB; layout(location=6) in vec4 iC; out vec2 vU; out vec4 vC;
// iA centre, life 0..1  iB start angle, radius, height, width  iC colour, spin
void main() { float u = float(gl_VertexID >> 1) / 39., v = float(gl_VertexID & 1), t = iA.w, e = 1. - pow(1. - t, 2.); float a = iB.x + u * 3.6 + iC.w * e; float r = iB.y * (.55 + .6 * e) * (1. - .25 * u); float w = iB.w * sin(3.14159 * u) * (1. - t * .5); vec3 p = iA.xyz + vec3(cos(a) * r, .1 + iB.z * (u * .55 + e * .65) + (v - .5) * w, sin(a) * r); gl_Position = uVP * vec4(p, 1.); vU = vec2(u, v); vC = vec4(iC.rgb, pow(1. - t, 1.2) * smoothstep(0., .08, t)); }`,
  COMMON + `in vec2 vU; in vec4 vC; out vec4 o; void main() { float e = clamp(1. - abs(vU.y * 2. - 1.), 0., 1.); float a = pow(e, 1.4) * pow(clamp(vU.x, 0., 1.), 1.6) * vC.a; o = vec4(vC.rgb * a, 0.); }`],
  down: [`#version 300 es
void main() { vec2 p = vec2(gl_VertexID & 1, gl_VertexID >> 1) * 4. - 1.; gl_Position = vec4(p, 0., 1.); }`, `#version 300 es
precision highp float; uniform sampler2D uT; uniform vec4 uP; out vec4 o; void main() { vec2 t = uP.xy, u = gl_FragCoord.xy * uP.zw; vec3 c = texture(uT, u).rgb * 4.; c += texture(uT, u + vec2(-1, -1) * t).rgb + texture(uT, u + vec2(1, -1) * t).rgb + texture(uT, u + vec2(-1, 1) * t).rgb + texture(uT, u + vec2(1, 1) * t).rgb; c /= 8.;
#ifdef CUT
  float l = max(c.r, max(c.g, c.b)); c *= smoothstep(.85, 1.6, l); c = min(c, 6.);
#endif
  o = vec4(c, 1.); }`],
  up: [null, `#version 300 es
precision highp float; uniform sampler2D uT; uniform vec4 uP; uniform float uK; out vec4 o; void main() { vec2 t = uP.xy, u = gl_FragCoord.xy * uP.zw; vec3 c = texture(uT, u + vec2(-1, 0) * t).rgb + texture(uT, u + vec2(1, 0) * t).rgb + texture(uT, u + vec2(0, 1) * t).rgb + texture(uT, u + vec2(0, -1) * t).rgb; c += (texture(uT, u + vec2(-.5, .5) * t).rgb + texture(uT, u + vec2(.5, .5) * t).rgb + texture(uT, u + vec2(-.5, -.5) * t).rgb + texture(uT, u + vec2(.5, -.5) * t).rgb) * 2.; o = vec4(c / 12. * uK, 1.); }`],
  final: [null, `#version 300 es
precision highp float; uniform sampler2D uT, uB; uniform vec4 uP, uG; out vec4 o; // uG: bloom, white flash, saturation, red edge
void main() { vec2 u = gl_FragCoord.xy * uP.zw; vec3 c = texture(uT, u).rgb + texture(uB, u).rgb * uG.x; c = c * (1. + c * .055) / (1. + c * .36) * 1.16; float l = dot(c, vec3(.25, .65, .1)); c = max(mix(vec3(l), c, uG.z), 0.); vec2 q = u - .5; float v = dot(q, q); c *= 1. - v * .32; c = mix(c, vec3(.9, .02, .02), uG.w * smoothstep(.1, .5, v)); c = mix(c, vec3(1.), uG.y); o = vec4(pow(c, vec3(1. / 2.2)), 1.); }`],
};
for (const k of ['up', 'final']) S[k][0] = S.down[0];
