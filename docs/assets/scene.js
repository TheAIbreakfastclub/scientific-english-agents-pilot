// L’objet 3D suit les emplacements .slot de la page et change de forme avec eux.
import{engine,mul,rotation,INK,MARKERS,STRIDE,rng}from'./engine.js';
import{SHAPES,POSE}from'./shapes.js';
const canvas=document.getElementById('scene');const calm=matchMedia('(prefers-reduced-motion:reduce)');
let paused=calm.matches;try{paused=paused||localStorage.getItem('sea-motion')==='off'}catch{}
const N=innerWidth<760?1300:2300;let E=null;try{E=canvas&&engine(canvas,N)}catch(e){E=null}
const api=window.seaScene={ready:!!E,accent:0,setAccent(i){this.accent=i;retarget();wake()},refresh(){pick(true);wake()},pause(v){paused=v;wake()},get paused(){return paused}};
document.documentElement.classList.toggle('no3d',!E);
const cache={},get=n=>cache[n]||(cache[n]=SHAPES[n](N));const buf=new Float32Array(N*STRIDE),R=rng(3),lag=Float32Array.from({length:N},()=>.075+R()*.095),phase=Float32Array.from({length:N},()=>R()*6.28);
let shape='',goal=null,slot=null,off=[0,0],size=0,rot=[0,0,0],spin=0,settled=0,raf=0,last=0,mx=0,my=0,px=0,py=0,quality=1,slow=.016;
const colour=c=>c<4?INK[c]:c===4?MARKERS[api.accent]:MARKERS[c-5];
function retarget(){if(!shape)return;goal=get(shape);settled=0}
function setShape(n){if(n===shape||!SHAPES[n])return;const first=!shape;shape=n;retarget();if(first){goal.forEach((b,i)=>{const k=i*STRIDE;buf.set(b.p,k);buf.set(b.q,k+3);buf.set(b.s,k+7);buf.set(colour(b.c),k+10)});rot=POSE[n].slice(0,3)}}
function centre(el){const r=el.getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2,Math.min(r.width,r.height)]}
function pick(force){let best=null,d=1e9;for(const s of document.querySelectorAll('.slot')){if(!s.offsetParent)continue;const c=centre(s),v=Math.abs(c[1]-innerHeight/2)-(s===slot?60:0);if(v<d){d=v;best=s}}
 if(!best){slot=null;return}if(best!==slot){if(slot){const a=centre(slot),b=centre(best);off=[off[0]+a[0]-b[0],off[1]+a[1]-b[1]];if(Math.abs(off[1])>innerHeight*1.5)off=[0,0]}slot=best;settled=0}
 setShape(best.dataset.shape);if(best.dataset.accent&&+best.dataset.accent!==api.accent){api.accent=+best.dataset.accent;retarget()}}
function resize(){const r=Math.min(devicePixelRatio||1,innerWidth<760?1.75:1.6)*quality;canvas.width=Math.round(canvas.clientWidth*r);canvas.height=Math.round(canvas.clientHeight*r)}
function frame(t){raf=0;const dt=Math.min(.2,(t-last)/1000||.016);last=t;if(dt<.19){slow+=(dt-slow)*.08;if(slow>.045&&quality>.55){quality*=.75;slow=.016;resize()}}pick();if(!slot)return void E.gl.clear(E.gl.COLOR_BUFFER_BIT);
 const instant=paused,k60=dt*60;let move=0;
 goal.forEach((b,i)=>{const o=i*STRIDE,f=instant?1:1-Math.pow(1-lag[i],k60);const c=colour(b.c),dx=b.p[0]-buf[o],dy=b.p[1]-buf[o+1],dz=b.p[2]-buf[o+2],m=Math.abs(dx)+Math.abs(dy)+Math.abs(dz);if(m>move)move=m;
  const s=instant||m<.22?0:(Math.min(m,.9)-.22)*.032*k60;buf[o]+=dx*f+Math.sin(phase[i])*s;buf[o+1]+=dy*f+Math.cos(phase[i]*1.7)*s;buf[o+2]+=dz*f+Math.sin(phase[i]*2.3)*s;
  let q=b.q,sg=q[0]*buf[o+3]+q[1]*buf[o+4]+q[2]*buf[o+5]+q[3]*buf[o+6]<0?-1:1,l=0;for(let j=0;j<4;j++){const v=buf[o+3+j]*sg;buf[o+3+j]=v+(q[j]-v)*f;l+=buf[o+3+j]**2}l=Math.sqrt(l);for(let j=0;j<4;j++)buf[o+3+j]/=l;
  for(let j=0;j<3;j++){buf[o+7+j]+=(b.s[j]-buf[o+7+j])*f;buf[o+10+j]+=(c[j]-buf[o+10+j])*f}});
 const ease=instant?1:1-Math.exp(-dt*5);off=[off[0]*(1-ease),off[1]*(1-ease)];const c=centre(slot);size=size?size+(c[2]-size)*ease:c[2];
 px+=(mx-px)*ease;py+=(my-py)*ease;const p=POSE[shape];if(!paused)spin+=dt;const vis=c[1]>-c[2]&&c[1]<innerHeight+c[2];
 const sway=Math.sin(spin*.42)*p[3];const goalR=[p[0]+py*.22,p[1]+sway+px*.4,p[2]];for(let i=0;i<3;i++)rot[i]+=(goalR[i]-rot[i])*ease;
 let M=rotation(rot[0]+(shape==='page'||shape==='fiche'?-.18:0),rot[1],rot[2]);if(p[4])M=mul(M,rotation(0,0,spin*.35));
 let data=buf;if(shape==='health'&&!paused){const b=Math.pow(Math.max(0,Math.sin(spin*3.4)),6)*.13;data=buf.slice();goal.forEach((g,i)=>{if(g.c===4){const o=i*STRIDE;for(let j=0;j<3;j++){const h=[.09,.1,.13][j];data[o+j]=h+(buf[o+j]-h)*(1+b)}}})}
 if(vis){const D=5.2,W=canvas.clientWidth,H=canvas.clientHeight,s=size*.92,kx=s/W,ky=s/H,X=(c[0]+off[0])/W*2-1,Y=1-(c[1]+off[1])/H*2,n=2,f=9,A=(f+n)/(f-n),B=-2*f*n/(f-n);
  // caméra en z=D ; le centre optique est déplacé sur l’emplacement
  const view=new Float32Array([D*kx,0,0,0, 0,D*ky,0,0, -X,-Y,-A,-1, X*D,Y*D,A*D+B,D]);E.upload(data,N);E.draw(N,{model:M,view,eye:[0,0,D],extent:1.75})}
 else{E.gl.bindFramebuffer(E.gl.FRAMEBUFFER,null);E.gl.clearColor(0,0,0,0);E.gl.clear(E.gl.COLOR_BUFFER_BIT)}
 if(!paused&&vis)wake()}
function wake(){if(E&&!raf&&!document.hidden)raf=requestAnimationFrame(frame)}
if(E){resize();addEventListener('resize',()=>{resize();wake()});addEventListener('scroll',wake,{passive:true});document.addEventListener('visibilitychange',wake);
 if(matchMedia('(hover:hover)').matches)addEventListener('pointermove',e=>{mx=e.clientX/innerWidth*2-1;my=e.clientY/innerHeight*2-1;if(!paused)wake()},{passive:true});
 canvas.addEventListener('webglcontextlost',e=>{e.preventDefault();E=null;document.documentElement.classList.add('no3d')});calm.addEventListener('change',e=>api.pause(e.matches));wake()}
window.dispatchEvent(new Event('sea-scene'));
