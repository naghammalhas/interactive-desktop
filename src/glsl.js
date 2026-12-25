export const COMMON = `
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float vn(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+vec2(1,1)),f.x),f.y);}
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<5;i++){s+=a*vn(p);p=mat2(1.6,1.2,-1.2,1.6)*p;a*=.5;}return s;}
vec3 tm(vec3 x){x=max(x,0.)*.92;return clamp(x*(2.51*x+.03)/(x*(2.43*x+.59)+.14),0.,1.);}
vec3 outc(vec3 c,vec2 fc){c=pow(tm(c),vec3(1./2.2));return c+(h21(fc+.37)-.5)/255.;}`;
// a painted, living sky: gradient, lit clouds, real moon phase, twinkling stars
export const SKY = `
uniform vec3 uZen,uHor,uCloud,uMoonDir,uSunDir;uniform float uStars,uT,uMoonP,uCover,uMoonS;
vec3 skyc(vec3 d){float y=max(d.z,-.05);vec3 c=mix(uHor,uZen,pow(clamp(y*1.5+.04,0.,1.),.62));
 float sd=max(dot(d,uSunDir),0.);c+=uCloud*(.28*pow(sd,6.)+.5*pow(sd,40.))*(1.-uStars);
 if(uStars>.01){vec2 g=vec2(atan(d.x,d.y),asin(clamp(d.z,-1.,1.)));for(int k=0;k<3;k++){float s=52.+float(k)*47.;vec2 q=g*s,i=floor(q),f=fract(q)-.5;float r=h21(i+float(k)*7.);vec2 o=vec2(h21(i+3.1),h21(i+9.7))-.5;float m=smoothstep(.93,1.,r);float l=length(f-o*.6);float tw=.65+.35*sin(uT*(1.+r*2.)+r*90.);c+=mix(vec3(1.,.86,.68),vec3(.72,.84,1.),h21(i+5.))*m*tw*uStars*(smoothstep(.10,.0,l)*1.5+.12*smoothstep(.4,0.,l));}
  float mw=fbm(vec2(g.x*2.2+g.y*1.7,g.y*3.4-g.x)*1.6);c+=vec3(.16,.15,.28)*uStars*pow(max(mw-.38,0.)*2.2,2.)*smoothstep(.75,.0,abs(g.y-.55-.5*g.x));}
 {vec3 mz=uMoonDir,mx=normalize(cross(vec3(0,0,1),mz)),my=cross(mz,mx);vec2 q=vec2(dot(d,mx),dot(d,my))/uMoonS;float r=length(q);if(dot(d,mz)>0.){float vis=smoothstep(.0,.35,uStars);float disc=smoothstep(1.,.96,r);float z=sqrt(max(0.,1.-r*r));float a=(uMoonP*2.-1.)*3.14159;float lit=smoothstep(-.06,.10,dot(vec3(q.x,q.y,z),vec3(-sin(a),0.,cos(a))));float cr=.82+.3*fbm(q*2.3+4.);c+=vec3(1.,.95,.82)*disc*(lit*1.7*cr+.03)*vis;c+=vec3(.55,.6,.8)*exp(-r*.42)*.22*vis*uStars*(.35+.65*(1.-abs(uMoonP*2.-1.)));}}
 if(d.z>.0){vec2 p=d.xy/(d.z+.16)*1.05+vec2(uT*.006,uT*.002);float n=fbm(p*1.25)+.35*(fbm(p*3.6+7.)-.5);float a=smoothstep(uCover,uCover+.24,n);if(a>.003){float n2=fbm(p*1.25+uSunDir.xy*.22+.02);float li=clamp(.62+(n-n2)*2.6,0.,1.3);vec3 cc=mix(mix(uZen,uHor,.55)*.85+uCloud*.10,uCloud,li);c=mix(c,cc,a*.93*smoothstep(.0,.13,d.z));}}
 return c;}`;
