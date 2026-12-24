// Petit moteur WebGL2 : des milliers de blocs « mots », éclairés avec ombres portées.
export const INK=[[.078,.137,.227],[.16,.235,.36],[.36,.44,.56],[.90,.925,.95]];
export const MARKERS=[[1,.88,.18],[.48,.89,.52],[1,.56,.74],[1,.66,.30],[.44,.79,1]];
const VS=`#version 300 es
layout(location=0) in vec3 p;layout(location=1) in vec3 n;layout(location=2) in vec3 ip;layout(location=3) in vec4 iq;layout(location=4) in vec3 is;layout(location=5) in vec3 ic;
uniform mat4 uM,uV,uL;out vec3 vN,vC,vW;out vec4 vS;out vec3 vP;
vec3 rot(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}
void main(){vec3 w=(uM*vec4(ip+rot(iq,p*is),1.)).xyz;vN=mat3(uM)*rot(iq,n);vC=ic;vW=w;vP=p*is;vS=uL*vec4(w,1.);gl_Position=uV*vec4(w,1.);}`;
const FS=`#version 300 es
precision highp float;precision highp sampler2DShadow;in vec3 vN,vC,vW,vP;in vec4 vS;uniform sampler2DShadow uD;uniform vec3 uSun,uEye;uniform float uA,uSoft;out vec4 o;
void main(){vec3 n=normalize(vN);float d=max(dot(n,uSun),0.);vec3 s=vS.xyz/vS.w*.5+.5;float sh=0.;s.z-=.0022;
for(int x=-1;x<=1;x++)for(int y=-1;y<=1;y++)sh+=texture(uD,vec3(s.xy+vec2(x,y)*uSoft,s.z));sh/=9.;
vec3 sky=mix(vec3(.60,.66,.76),vec3(.93,.96,1.),n.y*.5+.5);vec3 e=normalize(uEye-vW);float f=pow(1.-max(dot(n,e),0.),4.);float sp=pow(max(dot(reflect(-uSun,n),e),0.),28.);
float hi=smoothstep(.28,.45,max(vC.r,max(vC.g,vC.b))-min(vC.r,min(vC.g,vC.b)));vec3 li=sky*.62+vec3(1.,.97,.91)*d*sh*.66;li=mix(li*1.06,li*.36+.68,hi);
vec3 c=vC*li+vec3(.62,.74,.92)*f*.16+sp*sh*.10;o=vec4(pow(c,vec3(.94))*uA,uA);}`;
const DV=`#version 300 es
layout(location=0) in vec3 p;layout(location=2) in vec3 ip;layout(location=3) in vec4 iq;layout(location=4) in vec3 is;uniform mat4 uM,uL;
vec3 rot(vec4 q,vec3 v){return v+2.*cross(q.xyz,cross(q.xyz,v)+q.w*v);}void main(){gl_Position=uL*uM*vec4(ip+rot(iq,p*is),1.);}`;
const DF=`#version 300 es
precision mediump float;void main(){}`;
export const STRIDE=13;
export const mul=(a,b)=>{const o=new Float32Array(16);for(let c=0;c<4;c++)for(let r=0;r<4;r++)o[c*4+r]=a[r]*b[c*4]+a[4+r]*b[c*4+1]+a[8+r]*b[c*4+2]+a[12+r]*b[c*4+3];return o};
const norm=v=>{const l=Math.hypot(...v)||1;return v.map(x=>x/l)},cross=(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]],dot=(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2];
export const lookAt=(e,t,u=[0,1,0])=>{const z=norm(e.map((x,i)=>x-t[i])),x=norm(cross(u,z)),y=cross(z,x);return new Float32Array([x[0],y[0],z[0],0,x[1],y[1],z[1],0,x[2],y[2],z[2],0,-dot(x,e),-dot(y,e),-dot(z,e),1])};
export const ortho=(s,n,f)=>new Float32Array([1/s,0,0,0,0,1/s,0,0,0,0,-2/(f-n),0,0,0,-(f+n)/(f-n),1]);
export const rotation=(ax,ay,az)=>{const[a,b,c]=[Math.cos(ax),Math.cos(ay),Math.cos(az)],[d,e,f]=[Math.sin(ax),Math.sin(ay),Math.sin(az)];return mul(mul(new Float32Array([1,0,0,0,0,a,d,0,0,-d,a,0,0,0,0,1]),new Float32Array([b,0,-e,0,0,1,0,0,e,0,b,0,0,0,0,1])),new Float32Array([c,f,0,0,-f,c,0,0,0,0,1,0,0,0,0,1]))};
export function engine(canvas,max,{shadow=1024,opts={}}={}){
 const gl=canvas.getContext('webgl2',{alpha:true,antialias:true,premultipliedAlpha:true,powerPreference:'low-power',...opts});if(!gl)return null;
 const prog=(v,f)=>{const p=gl.createProgram();for(const[t,s]of[[gl.VERTEX_SHADER,v],[gl.FRAGMENT_SHADER,f]]){const h=gl.createShader(t);gl.shaderSource(h,s);gl.compileShader(h);gl.attachShader(p,h)}gl.linkProgram(p);if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));return p};
 const P=prog(VS,FS),D=prog(DV,DF),U=(p,...n)=>Object.fromEntries(n.map(x=>[x,gl.getUniformLocation(p,x)]));
 const u=U(P,'uM','uV','uL','uD','uSun','uEye','uA','uSoft'),du=U(D,'uM','uL');
 const box=[];for(let a=0;a<3;a++)for(const s of[-1,1]){const n=[0,0,0];n[a]=s;const b=(a+1)%3,c=(a+2)%3;const v=(i,j)=>{const p=[0,0,0];p[a]=s*.5;p[b]=i*.5;p[c]=j*.5;return[...p,...n]};const q=[v(-1,-1),v(1,-1),v(1,1),v(-1,1)];const t=s>0?[0,1,2,0,2,3]:[0,2,1,0,3,2];t.forEach(k=>box.push(...q[k]))}
 const vao=gl.createVertexArray();gl.bindVertexArray(vao);gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array(box),gl.STATIC_DRAW);
 for(const[i,o]of[[0,0],[1,12]]){gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,3,gl.FLOAT,false,24,o)}
 const ib=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,ib);gl.bufferData(gl.ARRAY_BUFFER,max*STRIDE*4,gl.DYNAMIC_DRAW);
 for(const[i,n,o]of[[2,3,0],[3,4,12],[4,3,28],[5,3,40]]){gl.enableVertexAttribArray(i);gl.vertexAttribPointer(i,n,gl.FLOAT,false,STRIDE*4,o);gl.vertexAttribDivisor(i,1)}
 const tex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tex);gl.texStorage2D(gl.TEXTURE_2D,1,gl.DEPTH_COMPONENT24,shadow,shadow);
 for(const[k,v]of[[gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE],[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]])gl.texParameteri(gl.TEXTURE_2D,k,v);
 const fb=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,tex,0);gl.drawBuffers([gl.NONE]);gl.bindFramebuffer(gl.FRAMEBUFFER,null);
 gl.enable(gl.DEPTH_TEST);gl.enable(gl.CULL_FACE);
 return{gl,upload(data,n){gl.bindBuffer(gl.ARRAY_BUFFER,ib);gl.bufferSubData(gl.ARRAY_BUFFER,0,data,0,n*STRIDE)},
 draw(n,{model,view,eye,sun=[.45,.78,.44],extent=1.6,center=[0,0,0],alpha=1,target=null,soft=1.2,clear=[0,0,0,0]}){
  const s=norm(sun),L=mul(ortho(extent,.1,extent*6),lookAt(center.map((c,i)=>c+s[i]*extent*3),center));
  gl.bindVertexArray(vao);gl.bindFramebuffer(gl.FRAMEBUFFER,fb);gl.viewport(0,0,shadow,shadow);gl.clear(gl.DEPTH_BUFFER_BIT);gl.useProgram(D);gl.uniformMatrix4fv(du.uM,false,model);gl.uniformMatrix4fv(du.uL,false,L);gl.drawArraysInstanced(gl.TRIANGLES,0,36,n);
  gl.bindFramebuffer(gl.FRAMEBUFFER,target);gl.viewport(0,0,canvas.width,canvas.height);gl.clearColor(...clear);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
  gl.useProgram(P);gl.uniformMatrix4fv(u.uM,false,model);gl.uniformMatrix4fv(u.uV,false,view);gl.uniformMatrix4fv(u.uL,false,L);gl.uniform3fv(u.uSun,s);gl.uniform3fv(u.uEye,eye);gl.uniform1f(u.uA,alpha);gl.uniform1f(u.uSoft,soft/shadow);gl.bindTexture(gl.TEXTURE_2D,tex);gl.uniform1i(u.uD,0);gl.drawArraysInstanced(gl.TRIANGLES,0,36,n)}}}
export const rng=s=>()=>{s|=0;s=s+0x6D2B79F5|0;let t=Math.imul(s^s>>>15,1|s);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296};
// quaternion : x suit la direction d, y au plus près de u
export function quat(d,u=[0,1,0]){let x=norm(d),z=cross(x,u);if(Math.hypot(...z)<1e-4)z=cross(x,[0,0,1]);z=norm(z);const y=cross(z,x);const m=[x[0],y[0],z[0],x[1],y[1],z[1],x[2],y[2],z[2]],t=m[0]+m[4]+m[8];let q;
 if(t>0){const s=Math.sqrt(t+1)*2;q=[(m[7]-m[5])/s,(m[2]-m[6])/s,(m[3]-m[1])/s,s/4]}else if(m[0]>m[4]&&m[0]>m[8]){const s=Math.sqrt(1+m[0]-m[4]-m[8])*2;q=[s/4,(m[1]+m[3])/s,(m[2]+m[6])/s,(m[7]-m[5])/s]}else if(m[4]>m[8]){const s=Math.sqrt(1+m[4]-m[0]-m[8])*2;q=[(m[1]+m[3])/s,s/4,(m[5]+m[7])/s,(m[2]-m[6])/s]}else{const s=Math.sqrt(1+m[8]-m[0]-m[4])*2;q=[(m[2]+m[6])/s,(m[5]+m[7])/s,s/4,(m[3]-m[1])/s]}return q}
