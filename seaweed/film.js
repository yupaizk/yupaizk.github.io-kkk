/* 石花膜：用 WebGL 畫出會透光、起皺、變黃、碎裂、融化的薄膜（示意，不是照片） */
window.Film = (function () {
  'use strict';
  var KEYS = ['wrinkle', 'age', 'mold', 'crack', 'melt', 'pulse'];
  var FS = `
precision highp float;
uniform vec2 res; uniform float px;
uniform vec4 f[3];      // x, y, 半徑, 種子
uniform vec3 tint[3];   // 透過率
uniform float rot[3]; uniform vec2 light;
uniform float wrinkle, age, mold, crack, melt, pulse;
float hash(vec2 p){ p=fract(p*vec2(123.34,456.21)); p+=dot(p,p+45.32); return fract(p.x*p.y); }
vec2 hash2(vec2 p){ return vec2(hash(p),hash(p+17.7)); }
float noise(vec2 p){ vec2 i=floor(p),u=fract(p); u=u*u*(3.-2.*u);
  return mix(mix(hash(i),hash(i+vec2(1,0)),u.x),mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),u.x),u.y); }
float fbm(vec2 p){ float a=.5,s=0.; for(int i=0;i<4;i++){ s+=a*noise(p); p=mat2(1.6,1.2,-1.2,1.6)*p; a*=.5; } return s; }
float height(vec2 p,float s){
  vec2 q=p*1.7+s; vec2 w=vec2(fbm(q),fbm(q+5.2));
  float ridge=1.-abs(2.*fbm(q*1.3+w*2.2)-1.);
  return mix(fbm(q)*.35, pow(ridge,3.)*.95+fbm(q*3.)*.2, wrinkle);
}
void main(){
  vec2 uv=gl_FragCoord.xy/px; vec3 col=vec3(1.);
  for(int i=0;i<3;i++){
    float R=f[i].z; if(R<=0.) continue;
    float s=f[i].w; vec2 p=(uv-f[i].xy)/R; float c=cos(rot[i]),n=sin(rot[i]); p=mat2(c,-n,n,c)*p;
    float shrink=1.+.16*wrinkle-.12*melt;
    p*=shrink;
    float wob=mix(.16,.34,wrinkle)*(1.-.7*melt);
    float edge=.92+wob*(fbm(normalize(p+1e-4)*1.5+s)-.5)*1.7+.03*wrinkle*(noise(normalize(p+1e-4)*9.+s)-.5);
    float d=length(p)-edge; float aa=1.4/R;
    float gap=0.;
    if(crack>.001){
      vec2 g=p*1.55+s, id=floor(g), fr=fract(g); float a=9.,b=9.;
      for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ vec2 o=vec2(float(x),float(y)); vec2 h=hash2(id+o); float l=length(o+h-fr); if(l<a){b=a;a=l;}else if(l<b)b=l; }
      gap=1.-smoothstep(crack*.09-aa*1.5,crack*.09+aa*1.5,b-a);
      gap*=step(.001,crack);
    }
    float shadow=smoothstep(.09,-.02,length(p-vec2(.02,-.035))-edge)*.07;
    float m=smoothstep(aa,-aa,d)*(1.-gap);
    col*=1.-shadow*(1.-m);
    if(m<=0.) continue;
    float e=.012; float h=height(p,s);
    vec2 g=vec2(height(p+vec2(e,0.),s)-h,height(p+vec2(0.,e),s)-h)/e;
    float rim=smoothstep(-.10,0.,d);
    float thick=.55+h*.75+rim*.8;
    vec3 t=mix(tint[i],tint[i]*vec3(.90,.72,.46),age);
    vec3 T=pow(t,vec3(thick));
    float lit=dot(normalize(vec3(-g*.24,1.)),normalize(vec3(light,.75)));
    T*=clamp(.66+.42*lit,0.,1.12);
    T+=pow(max(lit,0.),26.)*mix(.10,.26,1.-wrinkle)*.8;
    if(mold>.001){
      vec2 q=p*4.6+s*3., id=floor(q);
      for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){ vec2 o=id+vec2(float(x),float(y)); vec2 hh=hash2(o); if(hh.x>.62) continue;
        float r=(.12+.2*hh.y)*mold; float l=length(q-o-.2-.6*hash2(o+3.1))+(fbm(q*5.)-.5)*.16;
        T=mix(T,vec3(.20,.25,.21),smoothstep(r,r*.25,l)*.9); }
    }
    if(pulse>.001){ float v=fbm(p*1.3+s)*7.; float l=abs(fract(v)-.5); T=mix(T,vec3(.06,.34,.24),smoothstep(.07,.02,l)*pulse*.85*smoothstep(0.,-.12,d)); }
    col*=mix(vec3(1.),clamp(T,0.,1.),m);
  }
  gl_FragColor=vec4(col,1.);
}`;

  function Film(canvas, films) {
    this.canvas = canvas; this.films = films;
    this.light = [-.45, .6];  // 光從哪個方向來
    this.state = { wrinkle: .35, age: 0, mold: 0, crack: 0, melt: 0, pulse: 0 };
    var gl = this.gl = canvas.getContext('webgl', { antialias: false, preserveDrawingBuffer: false });
    if (!gl || !this.build()) { this.gl = null; canvas.classList.add('no-gl'); return; }
    var self = this;
    canvas.addEventListener('webglcontextlost', function (e) { e.preventDefault(); });
    canvas.addEventListener('webglcontextrestored', function () { self.build(); self.draw(); });
    new ResizeObserver(function () { self.draw(); }).observe(canvas);
  }
  Film.prototype.build = function () {
    var gl = this.gl, pr = gl.createProgram();
    [[gl.VERTEX_SHADER, 'attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}'], [gl.FRAGMENT_SHADER, FS]].forEach(function (x) {
      var s = gl.createShader(x[0]); gl.shaderSource(s, x[1]); gl.compileShader(s); gl.attachShader(pr, s);
    });
    gl.bindAttribLocation(pr, 0, 'a'); gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return false;
    gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 3, -1, -1, 3]), gl.STATIC_DRAW);
    gl.enableVertexAttribArray(0); gl.vertexAttribPointer(0, 2, gl.FLOAT, false, 0, 0);
    var u = this.u = {};
    ['res', 'px', 'f', 'tint', 'rot', 'light'].concat(KEYS).forEach(function (k) { u[k] = gl.getUniformLocation(pr, k); });
    return true;
  };
  /* 薄膜座標：x、y 是畫布的比例，r 是畫布短邊的比例 */
  Film.prototype.place = function (i) {
    var w = this.canvas.clientWidth, h = this.canvas.clientHeight, f = this.films[i];
    return { x: f.x * w, y: f.y * h, r: f.r * Math.min(w, h) };
  };
  Film.prototype.draw = function () {
    if (!this.gl || this.pending) return;
    this.pending = true;
    var self = this;
    requestAnimationFrame(function () {
      self.pending = false;
      var gl = self.gl, c = self.canvas, w = c.clientWidth, h = c.clientHeight;
      if (!w || !h) return;
      var px = Math.min(window.devicePixelRatio || 1, 1.5);
      if (c.width !== Math.round(w * px) || c.height !== Math.round(h * px)) { c.width = Math.round(w * px); c.height = Math.round(h * px); }
      gl.viewport(0, 0, c.width, c.height);
      var f = [], t = [], r = [];
      for (var i = 0; i < 3; i++) {
        var o = self.films[i];
        if (!o) { f.push(0, 0, 0, 0); t.push(1, 1, 1); r.push(0); continue; }
        var p = self.place(i);
        f.push(p.x, h - p.y, p.r, o.seed); t.push.apply(t, o.tint); r.push(o.rot || 0);
      }
      gl.uniform2f(self.u.res, w, h); gl.uniform1f(self.u.px, px);
      gl.uniform4fv(self.u.f, f); gl.uniform3fv(self.u.tint, t); gl.uniform1fv(self.u.rot, r); gl.uniform2fv(self.u.light, self.light);
      KEYS.forEach(function (k) { gl.uniform1f(self.u[k], self.state[k]); });
      gl.drawArrays(gl.TRIANGLES, 0, 3);
    });
  };
  /* 依序走過幾個狀態 */
  Film.prototype.to = function (steps, instant) {
    var self = this, run = this.run = (this.run || 0) + 1;
    if (instant) { Object.assign(this.state, steps[steps.length - 1]); return this.draw(); }
    (function next(n) {
      if (n >= steps.length) return;
      var from = Object.assign({}, self.state), to = steps[n], t0 = performance.now();
      (function tick(now) {
        if (run !== self.run) return;
        var t = Math.min(1, Math.max(0, (now - t0) / 1100)), e = t * t * (3 - 2 * t);
        KEYS.forEach(function (k) { self.state[k] = from[k] + (to[k] - from[k]) * e; });
        self.draw();
        if (t < 1) requestAnimationFrame(tick); else next(n + 1);
      })(t0);
    })(0);
  };
  return Film;
})();
