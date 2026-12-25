// The night sea. Deep blue by day; after dark the waves shine blue wherever they break, as they do on a few beaches on Earth.
// Nothing lives here and nobody speaks: there is the sea, its real sound, and sand to write on.
// The waves in the picture break at the moments they break in the recording. What is written on the sand is never saved or sent.
import * as THREE from 'three'; import { plate } from '../plate.js'; import * as K from '../kit.js'; import { svg } from '../icons.js'; const { V, clamp, damp, lerp } = K;
const TX = { ar: { write: 'اكتب على الرمل', off: 'صوت الموج: مسكّر', on: 'صوت الموج: لما يكون سطح المكتب ظاهر', always: 'صوت الموج: شغّال حتى ورا النوافذ', vol: 'صوت الموج' }, en: { write: 'Write on the sand', off: 'Sound of the waves: off', on: 'Sound of the waves: while the desktop is in view', always: 'Sound of the waves: on, behind windows too', vol: 'Sound of the waves' } };
const shore = x => 2.1 + .35 * Math.sin(x * .33 + .6) + .010 * x * x;
const lob = (x, f) => .86 + .16 * Math.sin(x * .9 + f * 3) + .08 * Math.sin(x * 2.3 + f * 5);
const NW = 4, NR = 8, IX = -2.75, IW = 4.45, IY = -1.25, IH = 2.6, CW = 1024, CH = 598;
const GL = `precision highp sampler2DArray;uniform sampler2DArray uSea;uniform sampler2D uFoam,uInk;uniform vec3 uCam,uSunL,uSkyL,uGl;uniform vec4 uW[${NW}],uS[${NW}],uRp[${NR}];uniform float uWet,uGlow,uDisc,uTime,uInkOn;
float shr(vec2 p){float q=clamp(p.x,-16.,16.);return p.y-(2.1+.35*sin(p.x*.33+.6)*exp(-max(abs(p.x)-16.,0.)*.1)+.010*q*q);}
float bed(float s){return s<0.?.075*min(-s,4.)+.035*max(-s-4.,0.):(s<16.?-(.10*s+.010*s*s):-(4.16+.42*(s-16.)));}
float lob(float x,float f){return .86+.16*sin(x*.9+f*3.)+.08*sin(x*2.3+f*5.);}
float crestAt(float x,vec4 w){return w.x+(.85*sin(x*.23+w.w*2.1)+.30*sin(x*.61+w.w*4.7)+.10*sin(x*1.7+w.w*9.))*smoothstep(0.,3.2,w.x);}
float hs(vec2 p,float s){float h=0.;for(int i=0;i<${NW};i++){vec4 w=uW[i];if(w.y<=.001)continue;float c=crestAt(p.x,w),d=s-c;float wf=mix(1.35,.30,smoothstep(6.5,3.2,c)),wb=mix(1.5,1.05,smoothstep(6.5,3.2,c));float q=d<0.?d/wf:d/wb;h+=w.y*(.82+.18*sin(p.x*.42+w.w*2.7))*exp(-q*q);}return h*smoothstep(-.1,.6,s);}
vec3 back(vec3 d,vec2 uv){vec3 s=skyc(d);if(uDisc>.002){float a=acos(clamp(dot(d,uSunDir),-1.,1.));s+=vec3(1.,.62,.28)*uDisc*(smoothstep(.028,.024,a)*2.6+.5*exp(-a*12.));}return s;}
vec3 skyr(vec3 d){float y=max(d.z,0.);vec3 c=mix(uHor,uZen,pow(clamp(y*1.5+.04,0.,1.),.55));vec2 p=d.xy/(y+.2)*1.05+vec2(uT*.006,uT*.002);float n=vn(p*1.1)*.65+vn(p*2.7+3.)*.35;return mix(c,uCloud*.75+uHor*.15,smoothstep(uCover+.02,uCover+.36,n)*.45*smoothstep(0.,.2,y));}
vec2 g1,g2;
vec3 sea(vec2 q,float k,float t){float f=fract(t/12.8)*32.,i=floor(f);vec3 a=textureGrad(uSea,vec3(q,i),g1*k,g2*k).rgb,b=textureGrad(uSea,vec3(q,mod(i+1.,32.)),g1*k,g2*k).rgb;return (mix(a,b,f-i)-.5)*8.;}
vec3 foamt(vec2 q,float k){return textureGrad(uFoam,q,g1*k,g2*k).rgb;}
float cov(float f,float c){return smoothstep(1.-c,1.-c+.24,f)*step(.01,c);}
float spark(vec2 p,float t){vec2 q=p*9.,i=floor(q),f=fract(q)-.5;float r=h21(i);vec2 o=(vec2(h21(i+3.),h21(i+8.))-.5)*.6;return step(.80,r)*smoothstep(.20,.0,length(f-o))*pow(.5+.5*sin(t*(1.+r*3.)+r*80.),3.);}
vec2 cam2uv(vec3 p){vec3 q=(p-uCam)*uR;return q.xy/max(-q.z,.01)/uTan*.5+.5;}
const vec3 GC=vec3(.09,.66,1.75),GH=vec3(.006,.17,1.0);
// the thin end of a wave, on both sides of the waterline: how far inside its edge we are, its foam and its light
void swash(vec2 q,float s,float wt,out float e,out float film,out float fo,out vec3 lit_){
 float rr=0.,fr=0.,kk=0.;e=-1e3;for(int i=0;i<${NW};i++){vec4 z=uS[i];if(z.z<=0.)continue;float ei=z.x*lob(q.x,uW[i].w)+s;if(ei>e){e=ei;rr=z.x;fr=z.y;kk=z.w;}}
 float e0=.04+.05*sin(uT*.5+q.x*.8)+s;if(e0>e){e=e0;}film=smoothstep(0.,.10,e);
 vec3 f1=foamt(vec2(q.x/2.3,(s+rr*.72)/2.3),.43),f2=foamt(q/1.2+.3,.83);
 float cs=max(exp(-max(e,0.)*2.4)*mix(.50,1.0,fr),(.16+.42*kk)*exp(-max(e,0.)*.50)*mix(.75,1.,fr))*step(0.,e);fo=cov(f1.r,cs)*(.70+.30*f1.g)*film;fo=max(fo,smoothstep(.045,.0,abs(e-.03))*mix(.35,.9,fr)*(.6+.4*f2.r));
 float ln=exp(-abs(e)*mix(5.,9.,step(0.,e)))*(.30+.9*kk)*mix(.55,1.,fr),inw=film*exp(-max(e,0.)*.9),sp=spark(q,uT)*(film*.8+wt*.22);
 lit_=GH*(ln*.55+inw*(.10+.35*kk)*f1.b+exp(-max(-e,0.)*1.7)*(1.-film)*.10*(.3+kk))+GC*(fo*(.18+.75*kk)*mix(.5,1.,fr)*(.3+.7*exp(-max(e,0.)*1.1))+sp*1.1);}
`;
const MAIN = `{
 vec3 ro=uCam+uR*vec3(uO,0.),rd=uR*vec3(n*uTan-uO*uIF,-1.),v=normalize(rd);float Zp=a<.5?1e5:Z;float id=texture2D(uD,uv).b*255.;bool sand=abs(id-1.)<.5&&a>.5;vec3 L=uSunL*.62+uSkyL*.75;
 float gl=0.;
 if(rd.z<-.0006){
  float t=-ro.z/rd.z;vec2 p1=(ro+rd*t).xy;float s1=shr(p1);bool sea1=s1>0.;
  if(sea1){float ta=(.5-ro.z)/rd.z;if(shr((ro+rd*ta).xy)<18.){float tp=ta,te=t;for(int i=1;i<=14;i++){float ti=mix(ta,te,float(i)/14.);vec3 q=ro+rd*ti;if(q.z<hs(q.xy,shr(q.xy))){float lo=tp,hi=ti;for(int k=0;k<4;k++){float m0=.5*(lo+hi);vec3 w=ro+rd*m0;if(w.z<hs(w.xy,shr(w.xy)))hi=m0;else lo=m0;}t=hi;break;}tp=ti;}}}
  vec3 p=ro+rd*t;float s=max(shr(p.xy),0.);
  float pw=t*uTan.x*.00104;g1=vec2(pw,0.);g2=v.xy/max(length(v.xy),.01)*pw/max(-v.z,.02);
  float Zs=Zp;if(sand&&Zp<60.)for(int i=0;i<3;i++){float u=-shr((ro+rd*Zs).xy);Zs=mix(Zs,(bed(-u)-ro.z)/rd.z,smoothstep(1.25,.9,u));}float ss=sand?shr((ro+rd*Zs).xy):1.;if(sea1&&(sand?ss>0.:t<Zp)){
   float far=t,h=hs(p.xy,s),dep=max(h-bed(s),0.);float hy=(hs(p.xy+vec2(0.,.06),s+.06)-hs(p.xy-vec2(0.,.06),s-.06))/.12;
   // small waves: the same worked-out sea at three sizes
   vec3 A=sea(p.xy/20.,1./20.,uTime),B=sea(mat2(.80,.60,-.60,.80)*p.xy/6.9,1./6.9,uTime*1.55+3.),D=sea(mat2(.92,-.39,.39,.92)*p.xy/67.,1./67.,uTime*.55);
   vec2 gb=vec2(B.x*.80-B.y*.60,B.x*.60+B.y*.80),g=(A.xy*.045+gb*.040)*mix(.40,1.,smoothstep(0.,6.,s))+D.xy*.030*smoothstep(6.,40.,far);
   float rf=0.;for(int i=0;i<${NR};i++){vec4 r=uRp[i];if(r.w<=0.)continue;vec2 q=p.xy-r.xy;float l=length(q),R=r.z*.85,e=l-R;float w=exp(-e*e*50./(1.+r.z))*r.w*exp(-r.z*.9);g+=q/max(l,.02)*sin(e*22./(1.+r.z*.5))*w*.35;rf+=w;}
   vec2 gw=g+vec2(0.,hy);vec3 N=normalize(vec3(-gw,1.));float ndv=max(dot(N,-v),.02);
   float lod=clamp(log2(max(pw/max(-v.z,.02),1e-4)*36.)/7.,0.,1.),sg=mix(.05,.14,lod);float F=.02+.98*pow(1.-ndv,5.*exp(-2.69*sg))/(1.+22.7*pow(sg,1.5));
   // through the surface: sand, then turquoise for a few steps, then the deep
   vec2 ru=clamp(uv-N.xy*vec2(-1.,.6)*.045*min(dep*2.,1.)/(1.+far*.12),.001,.999);float zr=1./max(iz(ru),1e-5);bool rs=abs(texture2D(uD,ru).b*255.-1.)<.5&&texture2D(uA,ru).r>.5;if(!rs&&zr<t){ru=uv;}
   vec3 bd=mix(vec3(.62,.50,.34)*L*.72,lit(ru),smoothstep(.2,.9,texture2D(uA,ru).r)*step(zr,60.)*(rs?1.:.80*exp(-dep*.8)));
   float dn=clamp(L.g*.7,0.,1.);if(s<9.&&dn>.05){vec2 cq=p.xy+v.xy/max(-v.z,.2)*dep;float c1=foamt(cq/2.7+vec2(uT*.021,uT*.013)+g*.10,.37).r,c2=foamt(cq.yx/2.3-vec2(uT*.017,-uT*.019)+g*.08,.43).r;bd*=.86+1.5*pow(min(c1,c2),2.6)*exp(-dep*.9)*smoothstep(.02,.25,dep)*dn;}
   bd*=mix(vec3(.50,.47,.45),vec3(1.),smoothstep(.0,.9,s));vec3 tr=exp(-dep*vec3(2.6,.95,.55)*1.9);vec3 bdy=mix(vec3(.008,.088,.190),vec3(.0022,.023,.112),1.-exp(-dep*1.7));bdy=mix(bdy,vec3(.0011,.0115,.066),smoothstep(7.,34.,s));bdy*=.90+.20*vn(p.xy*.035+uT*.004)+D.z*.03;
   float face=smoothstep(.10,.75,hy)*smoothstep(.10,.32,h);bdy+=vec3(.007,.115,.235)*face*.9; // light comes through a wave where it stands thin
   vec3 w=bd*tr+bdy*L*(1.-exp(-dep*1.9));
   vec3 rn=reflect(v,normalize(vec3(-g*.6-vec2(0.,hy*.7),1.)));rn.z=abs(rn.z)+.02+.16*sg*4.*(1.-abs(v.z));rn=normalize(rn);vec3 sk=skyr(rn);
   {float st=.3;for(int i=0;i<8;i++){vec3 q=p+rn*st;vec2 u=cam2uv(q);if(u.x<0.||u.x>1.||u.y>1.)break;float zq=dot(q-uCam,-uR[2]),zs=1./max(iz(u),1e-5);if(zs<zq&&zs>zq-st*.40-.12&&texture2D(uA,u).r>.5){sk=mix(sk,lit(u),.60*exp(-st*.42));break;}st*=2.05;}}
   vec3 col=mix(w,sk*mix(vec3(.46,.68,1.0),vec3(.8,.92,1.05),max(uGlow,uDisc)),F);
   vec3 ld=uGl.x>.5?uMoonDir:uSunDir;vec3 hv2=normalize(ld-v);vec2 dl=-hv2.xy/hv2.z-gw;float vr=mix(.0026,.012,lod);float gs=exp(-dot(dl,dl)/(2.*vr))/(6.283*vr);vec3 lc=uGl.x>.5?vec3(.60,.72,1.)*uGl.y:uSunL*uGl.y;col+=lc*min(gs*.0105,2.2)*mix(.45,1.,smoothstep(.5,5.,s));
   // foam
   float cv=.17*smoothstep(4.5,.3,s),cf=0.,gb2=0.;float bn=vn(vec2(p.x*.55,uT*.05)),bn2=vn(vec2(p.x*2.6,uT*.4));
   for(int i=0;i<${NW};i++){vec4 q=uW[i];if(q.z<=.001)continue;float c=crestAt(p.x,q),d=s-c;float br=q.z*smoothstep(.0,.55,q.x)*smoothstep(4.7,2.3,c+3.2*(vn(vec2(p.x*.42+q.w*7.,q.w))-.42)+.9*(bn2-.5));float lip=.30*bn2;cf=max(cf,br*smoothstep(-.70+lip,-.34+lip,d)*smoothstep(.75,-.15,d)*(.62+.38*smoothstep(-.1,-.4,d)));cv=max(cv,br*.66*step(0.,d)*exp(-d/2.3));
    gb2+=q.z*mix(1.,smoothstep(0.,.55,q.x),smoothstep(1.6,.2,s))*(.22+.30*smoothstep(6.5,3.6,c)+.48*br)*(d<0.?exp(d/.42):exp(-d/1.0))*smoothstep(8.5,5.5,c);}
   vec3 f1=foamt(p.xy/3.3+g*.05+vec2(uT*.004,0.),.303),f2=foamt(vec2(p.x/1.5,s/1.1+uT*.35),.8);float fo=max(cov(f1.r,cv)*(.72+.28*f1.g),cov(mix(f2.r,f1.g,.30),cf*.93)*(.66+.34*f2.g));
   float se,sf,so;vec3 sl;swash(p.xy,s,0.,se,sf,so,sl);float sw=smoothstep(1.3,.0,s);fo=mix(fo,max(so,fo*(1.-sw)),sw);
   {float zo=1./max(iz(uv+vec2(.0045,.0)),1e-5),zb=1./max(iz(uv-vec2(.0045,.0)),1e-5),zu=1./max(iz(uv+vec2(0.,.007)),1e-5);float nr=max(max(step(abs(zo-t),.45),step(abs(zb-t),.45)),step(abs(zu-t),.6));if(nr>0.&&t<40.&&!sand)fo=max(fo,cov(f1.r,.55+.3*sin(uT*.7+p.x))*.8);}
   fo*=smoothstep(70.,20.,far);col=mix(col,L*vec3(.93,.97,1.)*(.70+.26*f1.g),fo*.93);
   col=mix(col,uHor*vec3(.50,.72,.98)*.85,(1.-exp(-far*.0011))*.55);
   // the blue light: tiny living things that shine where water is stirred
   if(uGlow>.01){float ed=cov(f1.r,cv);float sp=spark(p.xy*vec2(1.,.8),uT)*smoothstep(11.,1.,s)*(.35+gb2)+spark(p.xy*2.3+4.,uT*1.3)*gb2;col+=uGlow*mix(vec3(1.),vec3(0.),sw)*(GH*(gb2*(.30+.55*f1.b+.6*face)+rf*.8+.05*smoothstep(8.,0.,s))+GC*(cf*(.12+.75*f2.r*f2.r+.35*f2.g*f1.b)+ed*gb2*.75+sp*1.5+rf*(.25+.6*f1.r)))+uGlow*sw*(sl+GC*cf*.5*f2.r+GH*rf*.8);}
   c=col;Z=t;a=1.;
  }else if(sand&&Zp<60.){ // the beach: dry, wet, or under the thin end of a wave
   vec3 q=ro+rd*Zs;float s2=shr(q.xy),up=-s2;pw=Zp*uTan.x*.00104;g1=vec2(pw,0.);g2=v.xy/max(length(v.xy),.01)*pw/max(-v.z,.02);
   float e,film,fo;vec3 sl;float wet0=smoothstep(-.35,.25,uWet*lob(q.x,1.7)-up);swash(q.xy,s2,wet0,e,film,fo,sl);
   float ink=0.;vec2 iu=(q.xy-vec2(${IX.toFixed(2)},${IY.toFixed(2)}))/vec2(${IW.toFixed(2)},${IH.toFixed(2)});if(uInkOn>.5&&iu.x>0.&&iu.x<1.&&iu.y>0.&&iu.y<1.){vec2 px=vec2(1.8/${CW}.,1.8/${CH}.);ink=texture2D(uInk,iu).r;float ix=texture2D(uInk,iu+vec2(px.x,0.)).r-texture2D(uInk,iu-vec2(px.x,0.)).r,iy=texture2D(uInk,iu+vec2(0.,px.y)).r-texture2D(uInk,iu-vec2(0.,px.y)).r;c*=1.-.50*ink;c*=1.+clamp(ix*-.55+iy*.75,-.5,.6);}
   float wt=max(wet0,film);c*=mix(vec3(1.),vec3(.50,.47,.45),wt);
   vec3 B=sea(q.xy/6.9,1./6.9,uTime*1.4);vec3 rn=normalize(reflect(v,normalize(vec3(-B.xy*.02*film,1.))));rn.z=abs(rn.z);float F=.02+.98*pow(1.-max(-v.z,.02),4.2)*.62;c=mix(c,skyr(rn)*vec3(.85,.94,1.),F*wt*mix(smoothstep(-.9,.0,e)*.75,1.,film));
   c=mix(c,vec3(.03,.12,.15)*L,film*.22*smoothstep(0.,1.2,e)*smoothstep(0.,.5,up));
   c=mix(c,L*vec3(.93,.97,1.)*.86,fo*.92);if(uGlow>.01)c+=uGlow*(sl+GC*ink*film*1.6);
  }
 }}`;
const load = u => new Promise((ok, no) => new THREE.TextureLoader().load(u, ok, undefined, no));
export default async function (app) {
  const [im, foam, plan] = await Promise.all([load('art/sea/swell.webp'), load('art/sea/foam.webp'), fetch('art/sea/waves.json').then(r => r.json())]); let seaT;
  { const N = 256, c = document.createElement('canvas'); c.width = N * 8; c.height = N * 4; const g = c.getContext('2d', { willReadFrequently: true }); g.drawImage(im.image, 0, 0); const D = new Uint8Array(N * N * 4 * 32); for (let i = 0; i < 32; i++) D.set(g.getImageData(i % 8 * N, (i >> 3) * N, N, N).data, i * N * N * 4); seaT = new THREE.DataArrayTexture(D, N, N, 32); im.dispose(); for (const t of [seaT, foam]) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.generateMipmaps = true; t.anisotropy = 8; t.colorSpace = THREE.NoColorSpace; t.needsUpdate = true; } }
  const ic = document.createElement('canvas'); ic.width = CW; ic.height = CH; const ig = ic.getContext('2d', { willReadFrequently: false }); ig.fillStyle = '#000'; ig.fillRect(0, 0, CW, CH); const inkT = new THREE.CanvasTexture(ic); inkT.colorSpace = THREE.NoColorSpace; inkT.generateMipmaps = false; inkT.minFilter = THREE.LinearFilter;
  const v4 = n => Array.from({ length: n }, () => new THREE.Vector4()), W = v4(NW), S = v4(NW), rp = v4(NR);
  const P = await plate('sea', app, { focus: 9, sway: .10, sat: 1.08, moon: [-.27, 1, .150], sun: [-.12, 1, .4], cover: .60, moonSize: .0135, glsl: GL, main: MAIN, uniforms: { uSea: { value: seaT }, uFoam: { value: foam }, uInk: { value: inkT }, uInkOn: { value: 0 }, uCam: { value: V() }, uSunL: { value: V() }, uSkyL: { value: V() }, uGl: { value: V() }, uW: { value: W }, uS: { value: S }, uRp: { value: rp }, uWet: { value: .6 }, uGlow: { value: 0 }, uDisc: { value: 0 }, uTime: { value: 0 } } });
  { const m = P.meta.matrix; P.U.uCam.value.set(m[0][3], m[1][3], m[2][3]); } const s = K.scene(); s.add(P.quad);
  // ---- the sound: one real recording, and the clock that both the sound and the waves follow -----------------------------------------
  const LEN = plan.len, tx = () => TX[app.set.lang] || TX.en, mode = () => app.set.waves || 'on', vol = () => app.set.wavesVol ?? .6; let ac, gain, src, t0 = 0, tau = plan.waves[4][0] - 5, dead = false;
  const want = () => mode() === 'always' || mode() === 'on' && !app.paused, level = (sec = 1.2) => { if (gain) { const g = gain.gain, n = ac.currentTime; g.cancelScheduledValues(n); g.setValueAtTime(g.value, n); g.linearRampToValueAtTime(want() ? vol() * vol() * 1.6 : 0, n + sec); } };
  const sound = async () => { if (dead || mode() === 'off') return level(.6); if (!ac) { ac = new AudioContext({ latencyHint: 'playback' }); gain = ac.createGain(); gain.gain.value = 0; gain.connect(ac.destination); try { const b = await ac.decodeAudioData(await (await fetch('art/sea/waves.ogg')).arrayBuffer()); if (dead) return; src = ac.createBufferSource(); src.buffer = b; src.loop = true; src.connect(gain); if (ac.state === 'running') begin(); else ac.onstatechange = () => { if (ac.state === 'running' && !t0) begin(); }; } catch (e) { app.send({ t: 'log', s: 'waves ' + e }); } } else if (want() && ac.state === 'suspended') ac.resume(); level(3); }; const begin = () => { if (t0 || dead) return; t0 = ac.currentTime - tau; src.start(0, tau % LEN); level(4); };
  const wake = () => { if (ac?.state === 'suspended' && want()) ac.resume(); }; addEventListener('pointerdown', wake); sound();
  // ---- the two buttons ------------------------------------------------------------------------------------------------------------------
  const bar = document.createElement('div'); bar.className = 'seabar solid'; const pad = document.createElement('div'); pad.className = 'seapad'; app.ui.root.append(bar, pad);
  const label = () => { bar.dir = app.set.lang === 'ar' ? 'rtl' : 'ltr'; bar.innerHTML = `<span data-act="sand">${svg('note')}${tx().write}</span><span data-act="waves" class="w ${mode()}" title="${tx()[mode()]}"><i></i><i></i><i></i></span>`; }; label();
  // ---- words on the sand ------------------------------------------------------------------------------------------------------------------
  let queue = [], page = null, state = 'none', hold = 0, big = [], inkDirty = false, inkUp = 0, last = null; const wipe = () => { ig.globalCompositeOperation = 'source-over'; ig.globalAlpha = 1; ig.fillStyle = '#000'; ig.fillRect(0, 0, CW, CH); inkDirty = true; };
  const FONT = 74, ST = 1.9, font = () => { ig.font = `400 ${FONT}px Playpen, "Segoe UI", sans-serif`; };
  const pages = txt => { font(); const out = []; let ln = []; const push = l => { ln.push(l); if (ln.length === 3) { out.push(ln); ln = []; } }; for (const par of txt.split(/\n+/)) { let cur = ''; for (let w of par.trim().split(/\s+/)) { if (!w) continue; while (ig.measureText(w).width > CW - 60) { let k = w.length; while (ig.measureText(w.slice(0, k)).width > CW - 60) k--; push(w.slice(0, k)); w = w.slice(k); } const n = cur ? cur + ' ' + w : w; if (ig.measureText(n).width > CW - 60) { push(cur); cur = w; } else cur = n; } if (cur) push(cur); } if (ln.length) out.push(ln); return out; };
  const nextPage = () => { page = queue.shift(); if (!page) { state = 'none'; return; } wipe(); state = 'write'; page = { l: page, i: 0, k: 0 }; };
  const writeInk = dt => { const L = page.l[page.i]; font(); const w = ig.measureText(L).width, rtl = /[\u0590-\u08ff]/.test(L); page.k += dt * 620 / Math.max(w, 60); const u = Math.min(1, page.k), y0 = 8 + (3 - page.l.length) * 34 + page.i * FONT * ST * 1.24, x0 = (CW - w) / 2; ig.save(); ig.beginPath(); rtl ? ig.rect(x0 + w * (1 - u) - 12, y0 - 40, w * u + 24, FONT * ST * 1.75) : ig.rect(x0 - 12, y0 - 40, w * u + 24, FONT * ST * 1.75); ig.clip(); ig.clearRect(0, 0, 0, 0); ig.translate(CW / 2, y0 + FONT * ST * .86); ig.scale(1, ST); ig.textAlign = 'center'; ig.direction = rtl ? 'rtl' : 'ltr'; ig.fillStyle = '#fff'; ig.strokeStyle = '#fff'; ig.lineWidth = 1.1; ig.fillText(L, 0, 0); ig.strokeText(L, 0, 0); ig.restore(); inkDirty = true; if (u >= 1) { page.i++; page.k = -.25; if (page.i >= page.l.length) { state = 'wait'; hold = 2.2 + page.l.join('').length * .035; } } };
  const toSand = (x, y) => { const r = K.ray(P.cam, x, y); if (r.d.z > -.01) return null; let k = -r.o.z / r.d.z; for (let i = 0; i < 3; i++) { const q = r.o.clone().addScaledVector(r.d, k), u = shore(q.x) - q.y; k = ((u > 0 ? .075 * Math.min(u, 4) : 0) - r.o.z) / r.d.z; } return r.o.clone().addScaledVector(r.d, k); };
  const finger = (a, b) => { const X = q => (q.x - IX) / IW * CW, Y = q => (1 - (q.y - IY) / IH) * CH; ig.strokeStyle = '#fff'; ig.lineCap = 'round'; ig.lineWidth = 11; ig.globalAlpha = .9; ig.beginPath(); ig.moveTo(X(a), Y(a)); ig.lineTo(X(b) + .01, Y(b)); ig.stroke(); ig.globalAlpha = 1; inkDirty = true; if (state !== 'write') { state = 'wait'; hold = 7; } };
  let rn = 0, lastR = 0; const ripple = (x, y, k = 1) => { rp[rn].set(x, y, 0, k); rn = (rn + 1) % NR; }; let glowK = 0;
  const waves = () => { // which waves are on their way, breaking or running back
    let n = 0; for (let i = 0; i < plan.waves.length && n < NW; i++) { const [t, k0] = plan.waves[i]; let a = tau % LEN - t; if (a > LEN - 12) a -= LEN; if (a < -LEN + 10) a += LEN; if (a < -10 || a > 7.5) continue; const f = i * 1.37 + .4; let k = k0; const bg = big.find(b => b.i === i); let R = .35 + 1.05 * k; if (bg) { R = bg.R; k = Math.max(k, .8); }
      const c = a < .45 ? .6 + 1.35 * -a + .075 * a * a * (a < 0 ? 1 : 0) : 0, A = a < .45 ? k * lerp(.44, .10, clamp((c - 3.6) / 9, 0, 1)) * clamp((a + 10) / 3, 0, 1) * lerp(.45, 1, clamp(c / 3.2, 0, 1)) : Math.max(0, .2 * k * (1 - (a - .45) * 1.6)); const b = a - .25, Tu = 1.5 + .35 * R, Td = 2.6 + .45 * R; let r = 0; if (b > 0) r = b < Tu ? R * (1 - (1 - b / Tu) ** 2) : R * Math.max(0, 1 - ((b - Tu) / Td) ** 1.7);
      W[n].set(Math.max(c, 0), A, clamp(k * 1.25, 0, 1) * clamp((7.5 - a) / 3, 0, 1), f); S[n].set(r, b < Tu ? 1 : clamp(1 - (b - Tu) / Td, 0, 1), r > 0 ? 1 : 0, clamp(k, 0, 1) * (b > 0 ? clamp(1.25 - b / (Tu + Td), 0, 1) : 0)); S[n].a = a; n++; if (bg && a > bg.end) big.splice(big.indexOf(bg), 1); }
    for (; n < NW; n++) { W[n].set(0, 0, 0, 0); S[n].set(0, 0, 0, 0); } };
  let idle = 0;
  return { scene: s, cam: P.cam, P, ui: { clock: { css: 'left:50%;top:17%;transform:translate(-50%,-50%)' }, icons: { n: 14, min: 12, swing: 0, at: (t, w, h) => ({ x: w * (.035 + .93 * t), y: h * .026 }) }, paper: { css: 'left:22px;top:15%;' } }, relabel: label,
    act(a) { if (a === 'sand') { app.type(pad, '', true, q => { q = q.trim().slice(0, 3000); if (!q) return; queue.push(...pages(q)); if (state === 'none' || state === 'wait' && !page) nextPage(); }); return true; } if (a === 'waves') { const L = ['on', 'always', 'off']; app.put('waves', L[(L.indexOf(mode()) + 1) % 3]); label(); app.ui.say(tx()[mode()], 3200); sound(); return true; } return false; },
    wheel(w) { if (mode() === 'off') return; app.put('wavesVol', +clamp(vol() + Math.sign(w) * .1, .1, 1).toFixed(1)); app.ui.say(tx().vol + ' ' + Math.round(vol() * 100) + '%', 1600); level(.3); }, pause() { sound(); },
    down(x, y) { const q = toSand(x, y); if (!q) return; if (q.y < shore(q.x) - .2) { if (P.pick(x / innerWidth, y / innerHeight).id === 1) { last = q; finger(q, q); } } else ripple(q.x, q.y, 1.5); },
    move(x, y, dn, ui) { if (!dn) { last = null; return; } if (last) { const q = toSand(x, y); if (q && q.distanceTo(last) > .02) { finger(last, q); last = q; } } }, up() { last = null; },
    party() { }, seek(x) { tau = x; if (src && t0) t0 = ac.currentTime - x; },
    update(dt, t) {
      const p = app.pal, e = p.e * Math.PI / 180, el = clamp(e, -.02, .60); P.U.uSunDir.value.set(-.10, 1, lerp(.045 + clamp(p.e, -2, 11) * .0115, Math.tan(Math.max(el, .012)), clamp((p.e - 11) / 9, 0, 1))).normalize(); P.update(t); P.set('sun', p.sun, 1); P.set('sky', p.sky); { const d = clamp((p.e - 12) / 14, 0, 1); P.sky({ ...p, hor: [p.hor[0] * lerp(1, .50, d), p.hor[1] * lerp(1, .70, d), p.hor[2] * lerp(1, .98, d)], zen: [p.zen[0] * lerp(1, .55, d), p.zen[1] * lerp(1, .72, d), p.zen[2] * lerp(1, .92, d)] }); } P.fog([p.hor[0] * .62, p.hor[1] * .74, p.hor[2] * .90], .0022);
      P.U.uSunL.value.set(...p.sun); P.U.uSkyL.value.set(...p.sky); const nt = clamp(p.stars, 0, 1); P.U.uGl.value.set(nt > .5 ? 1 : 0, nt > .5 ? (nt - .5) * 2 * (1 - Math.abs(app.moon * 2 - 1)) * .35 : (1 - nt * 2) * clamp((p.e + 4) / 6, 0, 1) * lerp(1, .22, clamp((p.e - 12) / 14, 0, 1)), 0); P.U.uDisc.value = clamp((p.e + 3) / 4, 0, 1) * clamp((20 - p.e) / 10, 0, 1); glowK += (clamp((nt - .25) / .6, 0, 1) - glowK) * damp(dt, 1.5); P.U.uGlow.value = glowK * .95;
      if (t0 && ac.state === 'running') { const q = ac.currentTime - t0, d = q - tau; tau = Math.abs(d) > 1 ? q : tau + dt + d * dt * 2; } else tau += dt; P.U.uTime.value = tau; waves(); let mx = 0; for (const q of S) mx = Math.max(mx, q.x); P.U.uWet.value = Math.max(P.U.uWet.value - dt * .035, mx, .25);
      for (const q of rp) if (q.w > 0) { q.z += dt; if (q.z > 4.5) q.w = 0; } lastR -= dt; const on = app.over && !app.overUI; if (on && Math.hypot(app.pvx, app.pvy) > 60 && lastR < 0) { const q = toSand(app.px, app.py); if (q && q.y > shore(q.x) + .1 && q.y < 24) { ripple(q.x, q.y, .7); lastR = .14; } }
      // words: written, left alone a moment, then two longer waves come for them
      if (state === 'write' && page) writeInk(dt); else if (state === 'wait') { hold -= dt; if (hold < 0) { const up = plan.waves.map((w, i) => ({ i, a: ((w[0] - tau % LEN) % LEN + LEN) % LEN })).filter(o => o.a > 2.2).sort((a, b) => a.a - b.a); big = [{ i: up[0].i, R: 4.0, end: 6.4 }, { i: up[1].i, R: 4.1, end: 6.4 }]; state = 'sea'; page = page || null; } }
      if (state !== 'none') { let any = false; ig.globalCompositeOperation = 'source-over'; for (let n = 0; n < NW; n++) { const q = S[n]; if (q.x < .9) continue; ig.fillStyle = `rgba(0,0,0,${Math.min(.5, dt * 1.15).toFixed(3)})`; for (let i = 0; i < 64; i++) { const x = IX + (i + .5) / 64 * IW, y = shore(x) - q.x * lob(x, W[n].w); const py = (1 - (y - IY) / IH) * CH; if (py > 0) { ig.fillRect(i * CW / 64, 0, CW / 64 + .5, py); any = true; } } } if (any) inkDirty = true; if (state === 'sea' && !big.length) { wipe(); page = null; if (queue.length) nextPage(); else state = 'none'; } }
      P.U.uInkOn.value = state === 'none' ? 0 : 1; if (inkDirty && ++inkUp % 2 === 0) { inkT.needsUpdate = true; inkDirty = false; }
      const q = app.idle > (state === 'none' ? 14 : 5) && !app.overUI; if (q !== idle) { idle = q; document.body.classList.toggle('hush', q); } },
    dispose() { dead = true; document.body.classList.remove('hush'); removeEventListener('pointerdown', wake); bar.remove(); pad.remove(); app.ui.clockEl.style.cssText = ''; if (ac) { try { gain.gain.cancelScheduledValues(0); gain.gain.setValueAtTime(gain.gain.value, ac.currentTime); gain.gain.linearRampToValueAtTime(0, ac.currentTime + .8); } catch { } setTimeout(() => ac.close(), 1000); } P.dispose(); seaT.dispose(); foam.dispose(); inkT.dispose(); } };
}
