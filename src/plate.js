// Shows a painted plate as a live picture: every light in it can be turned, coloured and dimmed,
// it has real depth (so the view shifts a little with the pointer and 3D things can stand inside it),
// (with solid: true they also hide behind what is painted in front of them), and every object knows its number (so it can be clicked).
import * as THREE from 'three'; import { COMMON, SKY } from './glsl.js';
const load = (u, o = {}) => new Promise((ok, no) => new THREE.TextureLoader().load(u, t => { t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = false; t.minFilter = t.magFilter = o.near ? THREE.NearestFilter : THREE.LinearFilter; ok(t); }, undefined, no));
export async function plate(name, app, opt = {}) {
  const base = 'art/' + name + '/', meta = await (await fetch(base + 'plate.json')).json(), G = meta.groups, B = meta.bloom || [];
  const T = await Promise.all([...G.map(g => load(base + g + '.webp')), load(base + 'depth.png', { near: 1 }), load(base + 'alpha.webp'), ...B.map(g => load(base + 'bloom_' + g + '.webp'))]);
  const bias = opt.focus || 9, amp = opt.sway ?? .16, tx = 18 / meta.lens, ty = tx / meta.aspect;
  const U = { uD: { value: T[G.length] }, uA: { value: T[G.length + 1] }, uV: { value: new THREE.Vector2(.92, .92) }, uO: { value: new THREE.Vector2() }, uTan: { value: new THREE.Vector2(tx, ty) }, uNear: { value: meta.near }, uIF: { value: 1 / bias }, uR: { value: new THREE.Matrix3() }, uP: { value: new THREE.Vector2() },
    uFog: { value: new THREE.Vector4(0, 0, 0, 0) }, uHov: { value: 0 }, uHk: { value: 0 }, uT: { value: 0 }, uZen: { value: new THREE.Vector3() }, uHor: { value: new THREE.Vector3() }, uCloud: { value: new THREE.Vector3() }, uMoonDir: { value: new THREE.Vector3(...(opt.moon || [.35, 1, .55])).normalize() }, uSunDir: { value: new THREE.Vector3(...(opt.sun || [-.5, .6, .3])).normalize() }, uStars: { value: 0 }, uMoonP: { value: .2 }, uMoonS: { value: opt.moonSize || .026 }, uCover: { value: opt.cover ?? .56 }, uSat: { value: opt.sat ?? 1.18 } };
  G.forEach((g, i) => { U['l' + i] = { value: T[i] }; U['w' + i] = { value: new THREE.Vector3(1, 1, 1) }; }); B.forEach((g, i) => { U['b' + i] = { value: T[G.length + 2 + i] }; U['v' + i] = { value: new THREE.Vector3() }; U['z' + i] = { value: meta.bloomZ?.[g] ?? 1 / bias }; });
  const mat = new THREE.ShaderMaterial({ uniforms: U, depthTest: !!opt.solid, depthWrite: true, depthFunc: THREE.AlwaysDepth, toneMapped: false,
    vertexShader: 'varying vec2 q;void main(){q=position.xy;gl_Position=vec4(position.xy,0.,1.);}',
    fragmentShader: `precision highp float;varying vec2 q;uniform sampler2D uD,uA;uniform vec2 uV,uO,uTan,uP;uniform float uSat,uNear,uIF,uHov,uHk;uniform mat3 uR;uniform vec4 uFog;
${G.map((g, i) => `uniform sampler2D l${i};uniform vec3 w${i};`).join('')}${B.map((g, i) => `uniform sampler2D b${i};uniform vec3 v${i};uniform float z${i};`).join('')}
float iz(vec2 u){vec2 t=texture2D(uD,u).rg;return (t.r*65280.+t.g*255.)/65535./uNear;}
vec3 lit(vec2 u){vec3 c=vec3(0.);${G.map((g, i) => `{vec3 t=texture2D(l${i},u).rgb;c+=pow(t,vec3(2.2))*w${i};}`).join('')}return c;}
${COMMON}${SKY}${opt.glsl || 'vec3 back(vec3 d,vec2 uv){return skyc(d);}'}
void main(){vec2 n=q*uV,o=uO/uTan;vec2 m=n;float z=0.;
 // March from near to far and stop at the first surface that really is there. Where the view has moved past the edge
 // of something, nothing matches: borrow the background right beside it instead of repeating the edge.
 float zm=1./uNear,dz=zm/26.;float hit=0.;vec2 ow=o;
 for(int i=0;i<=26;i++){float zi=zm-dz*float(i);vec2 t=n+ow*(zi-uIF);float w=iz(t*.5+.5);if(abs(w-zi)<=dz*.62){m=t;z=w;hit=1.;break;}}
 if(hit>.5){for(int k=0;k<2;k++){vec2 t=n+ow*(z-uIF);float w=iz(t*.5+.5);if(abs(w-z)<dz){m=t;z=w;}}}
 else{m=n-ow*uIF;float w0=iz(m*.5+.5);vec2 st=normalize(ow+1e-5)*vec2(.0027);float best=w0;vec2 bm=m;for(int i=1;i<20;i++){vec2 q1=m+st*float(i),q2=m-st*float(i);float a1=iz(q1*.5+.5),a2=iz(q2*.5+.5);if(a1<best*.7){best=a1;bm=q1;break;}if(a2<best*.7){best=a2;bm=q2;break;}}m=bm;}
 vec2 uv=clamp(m*.5+.5,.0005,.9995);z=iz(uv);
 vec3 c=vec3(0.);${G.map((g, i) => `{vec3 t=texture2D(l${i},uv).rgb;c+=pow(t,vec3(2.2))*w${i};}`).join('')}
 float a=texture2D(uA,uv).r;float Z=1./max(z,1e-5);float hv=0.;
 if(uHov>.5){float id=texture2D(uD,uv).b*255.;hv=step(abs(id-uHov),.5)*uHk;c*=1.+hv*.45;c+=hv*vec3(.05,.035,.015);}
 c=mix(c,uFog.rgb*a,clamp(1.-exp(-Z*uFog.a),0.,1.));
 if(a<.995){vec3 d=normalize(uR*vec3(m*uTan,-1.));c+=(back(d,uv))*(1.-a);}
 ${B.map((g, i) => `{vec3 t=texture2D(b${i},(n+ow*(z${i}-uIF))*.5+.5).rgb;c+=pow(t,vec3(2.2))*v${i};}`).join('')}
 ${opt.main || ''}
 float vg=dot(q*vec2(.62,.7),q*vec2(.62,.7));c*=1.-.24*vg*vg;c=max(mix(vec3(dot(c,vec3(.2126,.7152,.0722))),c,uSat),0.);
 gl_FragColor=vec4(outc(c,gl_FragCoord.xy),1.);
 float vz=a<.5?900.:Z;gl_FragDepth=clamp((-uP.x*vz+uP.y)/vz*.5+.5,0.,1.);}` });
  Object.assign(U, opt.uniforms || {}); const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat); quad.frustumCulled = false; quad.renderOrder = -1000;
  const cam = new THREE.PerspectiveCamera(); cam.matrixAutoUpdate = false; const M = new THREE.Matrix4().set(...meta.matrix.flat()); const off = new THREE.Vector2(); const near = .08, far = 1000; const V = new THREE.Vector2();
  const P = { quad, cam, U, meta, groups: G,
    set(g, rgb, k = 1) { const i = G.indexOf(g); if (i >= 0) U['w' + i].value.set(rgb[0], rgb[1], rgb[2]).multiplyScalar(k * meta.scale[g]); const j = B.indexOf(g); if (j >= 0) U['v' + j].value.set(rgb[0] ** .7, rgb[1] ** .7, rgb[2] ** .7).multiplyScalar(k * meta.bloomScale[g] * (opt.bloom ?? .55)); },
    bloom(g, rgb, k) { const j = B.indexOf(g); if (j >= 0) U['v' + j].value.set(...rgb).multiplyScalar(k * meta.bloomScale[g]); },
    sky(p) { U.uZen.value.set(...p.zen); U.uHor.value.set(...p.hor); U.uCloud.value.set(...p.cloud); U.uStars.value = p.stars; U.uMoonP.value = app.moon; },
    fog(c, k) { U.uFog.value.set(c[0], c[1], c[2], k); },
    update(t) {
      U.uT.value = t; const asp = innerWidth / innerHeight; let vy = .922, vx = vy * asp / meta.aspect; if (vx > .922) { vx = .922; vy = vx * meta.aspect / asp; } V.set(vx, vy); U.uV.value.copy(V);
      const s = app.sm; off.set((s.x - .5) * 2 * amp, -(s.y - .5) * 2 * amp * .55); U.uO.value.copy(off);
      cam.matrixWorld.copy(M).multiply(new THREE.Matrix4().makeTranslation(off.x, off.y, 0)); cam.matrixWorldInverse.copy(cam.matrixWorld).invert(); cam.position.setFromMatrixPosition(cam.matrixWorld);
      const fx = 1 / (tx * vx), fy = 1 / (ty * vy), A = -(far + near) / (far - near), Bz = -2 * far * near / (far - near); cam.projectionMatrix.set(fx, 0, -off.x * fx / bias, 0, 0, fy, -off.y * fy / bias, 0, 0, 0, A, Bz, 0, 0, -1, 0); cam.projectionMatrixInverse.copy(cam.projectionMatrix).invert(); U.uP.value.set(A, Bz); U.uR.value.setFromMatrix4(M);
    },
    /** object number + distance under a screen point (0..1) */
    pick(x, y) { const u = ((x * 2 - 1) * V.x) * .5 + .5, v = ((1 - y * 2) * V.y) * .5 + .5; const i = (Math.min(meta.size[1] - 1, Math.max(0, Math.round((1 - v) * meta.size[1]))) * meta.size[0] + Math.min(meta.size[0] - 1, Math.max(0, Math.round(u * meta.size[0])))) * 4; const D = P.data; if (!D) return { id: 0, z: 1e3 }; return { id: D[i + 2], z: 1 / Math.max(1e-4, (D[i] * 256 + D[i + 1]) / 65535 / meta.near) }; },
    hover(id, dt) { if (id && id !== U.uHov.value) { U.uHov.value = id; U.uHk.value = 0; } U.uHk.value += ((id ? 1 : 0) - U.uHk.value) * Math.min(1, dt * 9); },
    project(v, out = {}) { const p = v.clone().applyMatrix4(cam.matrixWorldInverse).applyMatrix4(cam.projectionMatrix); out.x = (p.x + 1) / 2 * innerWidth; out.y = (1 - p.y) / 2 * innerHeight; return out; },
    dispose() { T.forEach(t => t.dispose()); mat.dispose(); quad.geometry.dispose(); P.data = null; } };
  { const im = T[G.length].image, c = document.createElement('canvas'); c.width = im.width; c.height = im.height; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im, 0, 0); P.data = g.getImageData(0, 0, im.width, im.height).data; }
  P.update(0); return P;
}
