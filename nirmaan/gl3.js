// A small WebGL2 renderer for glTF models: textured GGX shading, softbox reflections, one shadowed key light, transparent output.
// Used by teaser5.html to draw its objects from code, one still picture per film frame.
const GL3 = (() => {
  const cv = document.createElement('canvas'), gl = cv.getContext('webgl2', { alpha: true, premultipliedAlpha: true, antialias: true, preserveDrawingBuffer: true });
  const M = {
    I: () => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1],
    mul: (a, b) => { const o = Array(16).fill(0); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) for (let k = 0; k < 4; k++) o[c * 4 + r] += a[k * 4 + r] * b[c * 4 + k]; return o; },
    T: (x, y, z) => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1], S: (x, y = x, z = x) => [x, 0, 0, 0, 0, y, 0, 0, 0, 0, z, 0, 0, 0, 0, 1],
    X: a => { const c = Math.cos(a), s = Math.sin(a); return [1, 0, 0, 0, 0, c, s, 0, 0, -s, c, 0, 0, 0, 0, 1]; }, Y: a => { const c = Math.cos(a), s = Math.sin(a); return [c, 0, -s, 0, 0, 1, 0, 0, s, 0, c, 0, 0, 0, 0, 1]; }, Z: a => { const c = Math.cos(a), s = Math.sin(a); return [c, s, 0, 0, -s, c, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1]; },
    Q: ([x, y, z, w]) => [1 - 2 * (y * y + z * z), 2 * (x * y + z * w), 2 * (x * z - y * w), 0, 2 * (x * y - z * w), 1 - 2 * (x * x + z * z), 2 * (y * z + x * w), 0, 2 * (x * z + y * w), 2 * (y * z - x * w), 1 - 2 * (x * x + y * y), 0, 0, 0, 0, 1],
    chain: (...m) => m.reduce((a, b) => M.mul(a, b)),
    persp: (fy, as, n, f) => { const t = 1 / Math.tan(fy / 2); return [t / as, 0, 0, 0, 0, t, 0, 0, 0, 0, (f + n) / (n - f), -1, 0, 0, 2 * f * n / (n - f), 0]; }, ortho: (s, n, f) => [1 / s, 0, 0, 0, 0, 1 / s, 0, 0, 0, 0, 2 / (n - f), 0, 0, 0, (f + n) / (n - f), 1],
    look: (e, c, u = [0, 1, 0]) => { const sub = (a, b) => a.map((v, i) => v - b[i]), nr = a => { const l = Math.hypot(...a); return a.map(v => v / l); }, cr = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]], dt = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2]; const z = nr(sub(e, c)), x = nr(cr(u, z)), y = cr(z, x); return [x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -dt(x, e), -dt(y, e), -dt(z, e), 1]; },
  };
  const VS = `#version 300 es
  layout(location=0) in vec3 p; layout(location=1) in vec3 n; layout(location=2) in vec2 t; uniform mat4 uM,uVP,uL; out vec3 P,N,O; out vec2 T; out vec4 S;
  void main(){ vec4 w=uM*vec4(p,1.); O=p; P=w.xyz; N=mat3(uM)*n; T=t; S=uL*w; gl_Position=uVP*w; }`;
  const FS = `#version 300 es
  precision highp float; precision highp sampler2DShadow; in vec3 P,N,O; in vec2 T; in vec4 S; out vec4 o;
  uniform sampler2D tC,tN,tA; uniform sampler2DShadow tS; uniform vec3 eye,keyDir,keyCol,amb,tint,emis; uniform vec4 box[6]; uniform vec3 boxC[6]; uniform vec4 gold; uniform float wash,rough,metal,glass,expo,shadowOn,marble,spot; uniform vec3 spotC;
  vec3 env(vec3 d,float r){ vec3 c=amb*(.55+.45*d.y); for(int i=0;i<6;i++){ float k=dot(d,box[i].xyz),b=.05+r*.75; c+=boxC[i]*smoothstep(box[i].w-b,box[i].w+b*.35,k)*mix(1.,.45,r);} return c; }
  float h31(vec3 p){ p=fract(p*.3183099+.1); p*=17.; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
  float ns(vec3 x){ vec3 i=floor(x),f=fract(x); f=f*f*(3.-2.*f); return mix(mix(mix(h31(i),h31(i+vec3(1,0,0)),f.x),mix(h31(i+vec3(0,1,0)),h31(i+vec3(1,1,0)),f.x),f.y),mix(mix(h31(i+vec3(0,0,1)),h31(i+vec3(1,0,1)),f.x),mix(h31(i+vec3(0,1,1)),h31(i+vec3(1,1,1)),f.x),f.y),f.z); }
  float fbm(vec3 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*ns(p); p=p*2.03+7.1; a*=.5; } return s; }
  void main(){
    vec3 V=normalize(eye-P),G=normalize(N); if(dot(G,V)<0.) G=-G; vec3 q1=dFdx(P),q2=dFdy(P); vec2 s1=dFdx(T),s2=dFdy(T); vec3 n=texture(tN,T).xyz*2.-1.;
    vec3 a=cross(q2,G),b=cross(G,q1),t=a*s1.x+b*s2.x,u=a*s1.y+b*s2.y; float iv=inversesqrt(max(dot(t,t),dot(u,u))+1e-20); vec3 Nn=normalize(mat3(t*iv,u*iv,G)*vec3(n.xy*(marble>0.?.35:1.),n.z));
    vec3 A=texture(tA,T).rgb; vec3 base=pow(texture(tC,T).rgb,vec3(2.2)); base=mix(base,tint*(wash>1.?1.:mix(.75,1.15,dot(base,vec3(.33)))),clamp(wash,0.,1.)); float R=clamp(rough>=0.?rough:A.g,.06,1.),mt=metal>=0.?metal:A.b,ao=A.r;
    if(marble>0.){ vec3 m=O*marble; float v=abs(fbm(m*3.+fbm(m*2.)*3.)-.47); base=mix(vec3(.30,.30,.34),vec3(.86,.85,.83),smoothstep(.0,.075,v))*mix(.86,1.,fbm(m*9.)); R=.26; mt=0.; if(O.y>gold.w){ base=gold.xyz; mt=1.; R=.24; } }
    float NV=max(dot(Nn,V),1e-3); vec3 F0=mix(vec3(.04),base,mt),L=normalize(keyDir),H=normalize(L+V); float NL=max(dot(Nn,L),0.),NH=max(dot(Nn,H),0.),VH=max(dot(V,H),0.),al=R*R,a2=al*al,D=a2/(3.14159*pow(NH*NH*(a2-1.)+1.,2.)),k=(R+1.)*(R+1.)/8.,Gm=1./((NV*(1.-k)+k)*(NL*(1.-k)+k)*4.); vec3 F=F0+(1.-F0)*pow(1.-VH,5.);
    float sh=1.; vec3 sc=S.xyz/S.w*.5+.5; if(shadowOn>0.&&all(greaterThan(sc,vec3(0.)))&&all(lessThan(sc,vec3(1.)))){ sh=0.; for(int i=-2;i<=2;i++) for(int j=-2;j<=2;j++) sh+=texture(tS,vec3(sc.xy+vec2(i,j)*1.6/1024.,sc.z-.0022)); sh/=25.; }
    if(spot>0.){ float d=length(sc.xy-.5)*2.; sh*=smoothstep(spot,spot*.72,d); }
    vec3 c=((1.-F)*(1.-mt)*base/3.14159+D*Gm*F)*keyCol*NL*sh; vec3 Rf=reflect(-V,Nn); vec4 r=R*vec4(-1,-.0275,-.572,.022)+vec4(1,.0425,1.04,-.04); float a4=min(r.x*r.x,exp2(-9.28*NV))*r.x+r.y; vec2 ab=vec2(-1.04,1.04)*a4+r.zw;
    vec3 sp=env(Rf,R)*(F0*ab.x+ab.y); c+=(1.-mt)*base*env(Nn,1.)*ao+sp*mix(1.,ao,.6)+emis;
    if(glass>0.){ float f=.05+.95*pow(1.-NV,4.); c=env(Rf,.12)*(f*1.5+.02)+emis*(.25+.75*NV); float al2=clamp(max(max(c.r,c.g),c.b)*.8+f*.35,0.,1.); c*=expo; c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); o=vec4(pow(clamp(c,0.,1.),vec3(1./2.2)),1.)*al2; return; }
    c*=expo; c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14); o=vec4(pow(clamp(c,0.,1.),vec3(1./2.2)),1.); }`;
  const prog = (vs, fs) => { const p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h); } gl.linkProgram(p); const u = {}; for (let i = 0, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); i < n; i++) { const a = gl.getActiveUniform(p, i).name; u[a.replace('[0]', '')] = gl.getUniformLocation(p, a); } return { p, u }; };
  const main = prog(VS, FS), dep = prog(`#version 300 es
  layout(location=0) in vec3 p; uniform mat4 uM,uL; void main(){ gl_Position=uL*uM*vec4(p,1.); }`, `#version 300 es
  precision highp float; void main(){}`);
  const st = gl.createTexture(), sf = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, st); gl.texImage2D(gl.TEXTURE_2D, 0, gl.DEPTH_COMPONENT24, 1024, 1024, 0, gl.DEPTH_COMPONENT, gl.UNSIGNED_INT, null);
  for (const [k, v] of [[gl.TEXTURE_MIN_FILTER, gl.LINEAR], [gl.TEXTURE_MAG_FILTER, gl.LINEAR], [gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE], [gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE], [gl.TEXTURE_COMPARE_MODE, gl.COMPARE_REF_TO_TEXTURE]]) gl.texParameteri(gl.TEXTURE_2D, k, v);
  gl.bindFramebuffer(gl.FRAMEBUFFER, sf); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.DEPTH_ATTACHMENT, gl.TEXTURE_2D, st, 0); gl.drawBuffers([gl.NONE]); gl.bindFramebuffer(gl.FRAMEBUFFER, null);
  const tex = src => { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); if (src instanceof Uint8Array) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, src); else { gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, src); gl.generateMipmap(gl.TEXTURE_2D); gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); } return t; };
  const WHITE = tex(new Uint8Array([255, 255, 255, 255])), FLAT = tex(new Uint8Array([128, 128, 255, 255])), MD = {};
  const mesh = (pos, nor, uv, idx) => { const v = gl.createVertexArray(); gl.bindVertexArray(v); [[pos, 3], [nor, 3], [uv, 2]].forEach(([d, n], i) => { gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, d, gl.STATIC_DRAW); gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, n, gl.FLOAT, false, 0, 0); }); gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, idx, gl.STATIC_DRAW); gl.bindVertexArray(null); return { v, n: idx.length, big: idx instanceof Uint32Array }; };
  async function load(dir, name) {
    const base = `${dir}/${name}/`, g = await (await fetch(`${base}${name}_1k.gltf`)).json(), bin = await (await fetch(base + g.buffers[0].uri)).arrayBuffer();
    const im = await Promise.all((g.images || []).map(async i => tex(await createImageBitmap(await (await fetch(base + i.uri)).blob(), { colorSpaceConversion: 'none' })))), tx = t => t ? im[g.textures[t.index].source] : null;
    const acc = i => { const a = g.accessors[i], b = g.bufferViews[a.bufferView], n = a.count * { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4 }[a.type]; return new ({ 5126: Float32Array, 5123: Uint16Array, 5125: Uint32Array }[a.componentType])(bin, (b.byteOffset || 0) + (a.byteOffset || 0), n); };
    const mats = g.materials.map(m => { const p = m.pbrMetallicRoughness || {}; return { C: tx(p.baseColorTexture) || WHITE, A: tx(p.metallicRoughnessTexture) || WHITE, N: tx(m.normalTexture) || FLAT, blend: m.alphaMode === 'BLEND', name: m.name }; });
    MD[name] = g.nodes.filter(n => 'mesh' in n).map(n => ({ name: n.name, L: M.chain(M.T(...(n.translation || [0, 0, 0])), n.rotation ? M.Q(n.rotation) : M.I()), prims: g.meshes[n.mesh].primitives.map(p => ({ ...mesh(acc(p.attributes.POSITION), acc(p.attributes.NORMAL), acc(p.attributes.TEXCOORD_0), acc(p.indices)), mat: mats[p.material] })) }));
  }
  function box() { const p = [], n = [], u = [], x = []; for (const [a, s] of [[0, 1], [0, -1], [1, 1], [1, -1], [2, 1], [2, -1]]) { const b = p.length / 3; for (const [i, j] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) { const v = [0, 0, 0]; v[a] = s; v[(a + 1) % 3] = i * s; v[(a + 2) % 3] = j; p.push(...v); const q = [0, 0, 0]; q[a] = s; n.push(...q); u.push(i, j); } x.push(b, b + 1, b + 2, b, b + 2, b + 3); } MD.box = [{ name: 'box', L: M.I(), prims: [{ ...mesh(new Float32Array(p), new Float32Array(n), new Float32Array(u), new Uint16Array(x)), mat: { C: WHITE, A: WHITE, N: FLAT, name: 'box' } }] }]; } box();
  // items: [{m: model, node?: name or test, M: matrix, keep?: use the node's own offset, tint, wash, rough, metal, marble, gold, emis, prim?: filter on the material}]
  function draw(w, h, cam, items, o = {}) {
    if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
    const VP = M.mul(M.persp(cam.fov, w / h, cam.near || .01, cam.far || 60), M.look(cam.eye, cam.at)), key = o.key || [.5, .9, .6], tg = o.target || cam.at, ln = Math.hypot(...key), kd = key.map(v => v / ln), rs = o.span || 1, L = M.mul(M.ortho(rs, .01, rs * 8), M.look(tg.map((v, i) => v + kd[i] * rs * 4), tg, Math.abs(kd[1]) > .98 ? [0, 0, 1] : [0, 1, 0]));
    const list = []; for (const it of items) for (const nd of MD[it.m]) { if (it.node && (typeof it.node === 'function' ? !it.node(nd.name) : nd.name !== it.node)) continue; const W = it.node && !it.keep ? it.M : M.mul(it.M, nd.L); for (const p of nd.prims) if (!it.prim || it.prim(p.mat)) list.push([p, W, it]); }
    gl.enable(gl.DEPTH_TEST); gl.disable(gl.BLEND); gl.bindFramebuffer(gl.FRAMEBUFFER, sf); gl.viewport(0, 0, 1024, 1024); gl.clear(gl.DEPTH_BUFFER_BIT);
    if (o.shadow !== false) { gl.useProgram(dep.p); gl.uniformMatrix4fv(dep.u.uL, false, L); for (const [p, W, it] of list) { if (p.mat.blend || it.noShadow) continue; gl.uniformMatrix4fv(dep.u.uM, false, W); gl.bindVertexArray(p.v); gl.drawElements(gl.TRIANGLES, p.n, p.big ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT, 0); } }
    gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, w, h); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT); gl.useProgram(main.p); const u = main.u, f3 = (n, v) => gl.uniform3fv(u[n], v), f1 = (n, v) => gl.uniform1f(u[n], v);
    gl.uniformMatrix4fv(u.uVP, false, VP); gl.uniformMatrix4fv(u.uL, false, L); f3('eye', cam.eye); f3('keyDir', kd); f3('keyCol', o.keyCol || [3, 3, 3]); f3('amb', o.amb || [.05, .05, .06]); f1('expo', o.expo || 1); f1('shadowOn', o.shadow === false ? 0 : 1); f1('spot', o.spot || 0);
    const bx = (o.boxes || []).slice(0, 6); while (bx.length < 6) bx.push([0, 1, 0, 2, 0, 0, 0]); gl.uniform4fv(u.box, bx.flatMap(b => { const l = Math.hypot(b[0], b[1], b[2]); return [b[0] / l, b[1] / l, b[2] / l, b[3]]; })); gl.uniform3fv(u.boxC, bx.flatMap(b => b.slice(4, 7)));
    gl.uniform1i(u.tC, 0); gl.uniform1i(u.tN, 1); gl.uniform1i(u.tA, 2); gl.uniform1i(u.tS, 3); gl.activeTexture(gl.TEXTURE3); gl.bindTexture(gl.TEXTURE_2D, st);
    list.sort((a, b) => !!a[0].mat.blend - !!b[0].mat.blend);
    for (const [p, W, it] of list) {
      const m = p.mat; if (m.blend) { gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE_MINUS_SRC_ALPHA); gl.depthMask(false); }
      gl.uniformMatrix4fv(u.uM, false, W); [m.C, m.N, m.A].forEach((t, i) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); });
      f3('tint', it.tint || [1, 1, 1]); f1('wash', it.wash || 0); f1('rough', it.rough == null ? -1 : it.rough); f1('metal', it.metal == null ? (m.name === 'box' ? 0 : -1) : it.metal); f1('marble', it.marble || 0); gl.uniform4fv(u.gold, it.gold || [.86, .6, .22, 9]); f3('emis', (it.emisOn ? it.emisOn(m) : it.emis) || [0, 0, 0]); f1('glass', m.blend ? 1 : 0);
      gl.bindVertexArray(p.v); gl.drawElements(gl.TRIANGLES, p.n, p.big ? gl.UNSIGNED_INT : gl.UNSIGNED_SHORT, 0); if (m.blend) { gl.disable(gl.BLEND); gl.depthMask(true); }
    }
    return cv;
  }
  function lathe(name, prof, handle) { // a turned shape from [radius, height] pairs, plus an optional cup handle
    const p = [], n = [], u = [], x = [], nu = 72, add = (rows, cols, f) => { const b = p.length / 3; for (let i = 0; i <= rows; i++) for (let j = 0; j <= cols; j++) { const [P, N] = f(i, j); p.push(...P); n.push(...N); u.push(j / cols, i / rows); } for (let i = 0; i < rows; i++) for (let j = 0; j < cols; j++) { const a = b + i * (cols + 1) + j; x.push(a, a + 1, a + cols + 2, a, a + cols + 2, a + cols + 1); } };
    add(prof.length - 1, nu, (i, j) => { const a = j / nu * Math.PI * 2, q = prof[Math.max(0, i - 1)], r = prof[Math.min(prof.length - 1, i + 1)], dr = r[0] - q[0], dy = r[1] - q[1], l = Math.hypot(dr, dy) || 1; return [[prof[i][0] * Math.cos(a), prof[i][1], prof[i][0] * Math.sin(a)], [dy / l * Math.cos(a), -dr / l, dy / l * Math.sin(a)]]; });
    if (handle) { const [cx, cy, R, r] = handle; add(28, 14, (i, j) => { const a = lerp3(-1.45, 1.45, i / 28), b = j / 14 * Math.PI * 2, d = [Math.cos(a), Math.sin(a) * 1.15], N = [d[0] * Math.cos(b), d[1] * Math.cos(b), Math.sin(b)]; return [[cx + d[0] * R + N[0] * r, cy + d[1] * R + N[1] * r, N[2] * r * 1.5], N]; }); }
    MD[name] = [{ name, L: M.I(), prims: [{ ...mesh(new Float32Array(p), new Float32Array(n), new Float32Array(u), new Uint16Array(x)), mat: { C: WHITE, A: WHITE, N: FLAT, name: 'box' } }] }];
  }
  const solid = (name, p, n, u, x) => { MD[name] = [{ name, L: M.I(), prims: [{ ...mesh(new Float32Array(p), new Float32Array(n), new Float32Array(u), new Uint16Array(x)), mat: { C: WHITE, A: WHITE, N: FLAT, name: 'box' } }] }]; };
  function rbox(name, [hx, hy, hz], r) { // a box with rounded edges, half sizes hx hy hz
    const p = [], n = [], u = [], x = [], hs = [hx, hy, hz], at = h => [-h, -h + r * .12, -h + r * .45, -h + r, h - r, h - r * .45, h - r * .12, h];
    for (const [a, s] of [[0, 1], [0, -1], [1, 1], [1, -1], [2, 1], [2, -1]]) { const b = (a + 1) % 3, c = (a + 2) % 3, B = at(hs[b]), C = at(hs[c]), o = p.length / 3;
      for (let i = 0; i < 8; i++) for (let j = 0; j < 8; j++) { const q = [0, 0, 0]; q[a] = s * hs[a]; q[b] = B[i] * s; q[c] = C[j]; const k = q.map((v, m) => Math.max(-hs[m] + r, Math.min(hs[m] - r, v))), d = q.map((v, m) => v - k[m]), l = Math.hypot(...d) || 1; p.push(...k.map((v, m) => v + d[m] / l * r)); n.push(...d.map(v => v / l)); u.push(i / 7, j / 7); }
      for (let i = 0; i < 7; i++) for (let j = 0; j < 7; j++) { const e = o + i * 8 + j; x.push(e, e + 8, e + 9, e, e + 9, e + 1); } }
    solid(name, p, n, u, x);
  }
  const lerp3 = (a, b, k) => a + (b - a) * k;
  function project(w, h, cam, p) { const m = M.mul(M.persp(cam.fov, w / h, cam.near || .01, cam.far || 60), M.look(cam.eye, cam.at)), q = [0, 1, 2, 3].map(r => m[r] * p[0] + m[4 + r] * p[1] + m[8 + r] * p[2] + m[12 + r]); return [(q[0] / q[3] * .5 + .5) * w, (.5 - q[1] / q[3] * .5) * h]; }
  return { M, load, draw, lathe, rbox, project, cv, MD };
})();
