/* Logo MS em 3D (WebGL puro, sem biblioteca). Gerado por _fonte/logo3d/malha.py: nao editar o arquivo de assets.
   Uso: <span data-logo3d="placa|solta"><img ...reserva...></span>. Sem WebGL, fica a imagem. */
(function () {
  "use strict";
  var D = __DADOS__;
  var alvos = [].slice.call(document.querySelectorAll("[data-logo3d]"));
  if (!alvos.length) return;
  var calmo = window.matchMedia && matchMedia("(prefers-reduced-motion: reduce)").matches;
  var mouse = window.matchMedia && matchMedia("(hover:hover) and (pointer:fine)").matches;

  function bytes(b64) { var s = atob(b64), a = new Uint8Array(s.length); for (var i = 0; i < s.length; i++) a[i] = s.charCodeAt(i); return a; }
  var malha;
  function abrir() {
    if (malha) return malha;
    var u = bytes(D.malha), n = D.nv, dv = new DataView(u.buffer), v = new Float32Array(n * 6), i, k, o = 0, ac;
    for (k = 0; k < 3; k++) for (i = 0, ac = 0; i < n; i++, o += 2) { ac = (ac + dv.getInt16(o, true)) << 16 >> 16; v[i * 6 + k] = ac * D.q; }
    for (k = 0; k < 3; k++) for (i = 0; i < n; i++, o++) v[i * 6 + 3 + k] = dv.getInt8(o) / 127;
    var ix = new Uint16Array(D.ni);
    for (i = 0, ac = 0; i < D.ni; i++, o += 2) { ac = (ac + dv.getUint16(o, true)) & 65535; ix[i] = ac; }
    return (malha = { v: v, ix: ix, h: bytes(D.altura) });
  }

  var VS = "attribute vec3 p,n;uniform mat3 R;uniform vec3 off;uniform vec4 cam;varying vec3 vp,vn,vo;" +
    "void main(){vo=p;vec3 w=R*(p+off);vp=w;vn=R*n;float z=cam.x-w.z;gl_Position=vec4(w.xy*cam.y,(z-cam.z)/(cam.w-cam.z)*2.*z-z,z);}";
  var FS = "#ifdef GL_FRAGMENT_PRECISION_HIGH\nprecision highp float;\n#else\nprecision mediump float;\n#endif\n" +
    "varying vec3 vp,vn,vo;uniform mat3 R;uniform vec3 cor;uniform vec4 mat;uniform float som,dist,bojo;uniform vec2 hz;uniform sampler2D alt;" +
    // estudio: caixa de luz grande em cima a esquerda, faixa a direita, chao claro
    "float cx(vec3 d,vec3 c,vec3 a,vec3 b,vec2 t,float s){float k=dot(d,c);if(k<=0.)return 0.;vec2 q=abs(vec2(dot(d,a),dot(d,b))/k)-t;return (1.-smoothstep(-s,s,q.x))*(1.-smoothstep(-s,s,q.y));}" +
    "vec3 amb(vec3 d,float r){float s=.05+r*.9;" +
      "vec3 c=mix(vec3(.012,.010,.016),vec3(.34,.33,.36),smoothstep(-.35,1.,d.y));" +
      "c+=vec3(3.4,3.3,3.2)*cx(d,vec3(-.45,.63,.63),vec3(.81,0.,.58),vec3(.37,.77,-.52),vec2(.62,.40),s);" +
      "c+=vec3(2.4,2.3,2.4)*cx(d,vec3(.93,.12,.34),vec3(-.34,0.,.93),vec3(-.11,.99,-.04),vec2(.16,1.1),s);" +
      "c+=vec3(.5,.42,.36)*(1.-smoothstep(-.95,-.25,d.y));return c;}" +
    "float H(vec2 q){return hz.x+hz.y*texture2D(alt,q/2.7+.5).r;}" +
    "void main(){vec3 N=normalize(vn+R*vec3(vo.xy*bojo,0.)),V=normalize(vec3(0.,0.,dist)-vp),L=normalize(vec3(-.75,1.,.95));" +
      "vec3 l=L*R;float lz=max(l.z,.12),sb=0.,ao=0.;" +
      // sombra: caminha ate a luz pelo mapa de altura
      "vec3 o=vo+N*R*.012;for(int i=1;i<13;i++){float t=float(i)*.026;vec3 q=o+l/lz*t;float a=H(q.xy)-q.z;sb=max(sb,smoothstep(0.,.02+t*.35,a));}" +
      "for(int i=0;i<8;i++){float g=float(i)*.785+.4;float rr=i/2*2==i?.055:.12;ao+=clamp((H(vo.xy+vec2(cos(g),sin(g))*rr)-vo.z)/rr,0.,1.);}" +
      "float frente=smoothstep(-.1,.3,(N*R).z);sb*=som*frente;ao=1.-ao/8.*.85*som*frente;" +
      "float nl=dot(N,L),df=max(nl*.8+.2,0.)*(1.-sb*.82);" +
      "vec3 c=cor*(df*1.14+(.16+.14*N.y)*ao);" +
      "float fr=mat.y+(1.-mat.y)*pow(1.-max(dot(N,V),0.),5.);" +
      "vec3 r=reflect(-V,N);c+=amb(r,mat.x)*fr*mat.z*ao*(1.-sb*.6);" +
      "vec3 h=normalize(L+V);c+=vec3(1.,.98,.95)*pow(max(dot(N,h),0.),mat.w)*.35*(1.-sb);" +
      "c=c/(1.+max(c-.8,0.)*.7);gl_FragColor=vec4(pow(clamp(c,0.,1.),vec3(1./2.2)),1.);}";

  function rot(x, y, z) {
    var a = Math.cos(x), b = Math.sin(x), c = Math.cos(y), d = Math.sin(y), e = Math.cos(z), f = Math.sin(z);
    // Rx * Ry * Rz, por colunas
    return [c * e, a * f + b * d * e, b * f - a * d * e, -c * f, a * e - b * d * f, b * e + a * d * f, d, -b * c, a * c];
  }
  var prende = function (v, a, b) { return v < a ? a : v > b ? b : v; };
  var sai = function (t) { t = prende(t, 0, 1); return 1 - Math.pow(1 - t, 4); };
  var mola = function (t) { t = prende(t, 0, 1); return t === 1 ? 1 : 1 - Math.exp(-6.5 * t) * Math.cos(8.5 * t) * (1 - t); };

  function montar(el) {
    var placa = el.getAttribute("data-logo3d") !== "solta";
    var cv = document.createElement("canvas");
    cv.setAttribute("aria-hidden", "true");
    var gl = cv.getContext("webgl", { alpha: true, antialias: true, premultipliedAlpha: true, powerPreference: "low-power" });
    if (!gl) return;
    var m = abrir(), pr, U = {}, tam = 0;

    function preparar() {
      function sh(t, s) { var o = gl.createShader(t); gl.shaderSource(o, s); gl.compileShader(o); return o; }
      pr = gl.createProgram();
      gl.attachShader(pr, sh(gl.VERTEX_SHADER, VS)); gl.attachShader(pr, sh(gl.FRAGMENT_SHADER, FS)); gl.linkProgram(pr);
      if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return false;
      gl.useProgram(pr);
      ["R", "off", "cam", "cor", "mat", "som", "dist", "bojo", "hz", "alt"].forEach(function (k) { U[k] = gl.getUniformLocation(pr, k); });
      gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ARRAY_BUFFER, m.v, gl.STATIC_DRAW);
      gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, gl.createBuffer()); gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, m.ix, gl.STATIC_DRAW);
      [["p", 0], ["n", 12]].forEach(function (a) { var i = gl.getAttribLocation(pr, a[0]); gl.enableVertexAttribArray(i); gl.vertexAttribPointer(i, 3, gl.FLOAT, false, 24, a[1]); });
      gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
      gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.LUMINANCE, 192, 192, 0, gl.LUMINANCE, gl.UNSIGNED_BYTE, m.h);
      [gl.TEXTURE_WRAP_S, gl.TEXTURE_WRAP_T].forEach(function (w) { gl.texParameteri(gl.TEXTURE_2D, w, gl.CLAMP_TO_EDGE); });
      [gl.TEXTURE_MIN_FILTER, gl.TEXTURE_MAG_FILTER].forEach(function (w) { gl.texParameteri(gl.TEXTURE_2D, w, gl.LINEAR); });
      gl.enable(gl.DEPTH_TEST); gl.enable(gl.CULL_FACE); gl.clearColor(0, 0, 0, 0);
      return true;
    }
    if (!preparar()) return;

    var S = { ry: 0, rx: 0, ax: 0, ay: 0, dx: 0, dy: 0, mx: 0, my: 0, t0: 0, vivo: 0, vista: false, raf: 0, ult: 0, puxa: null, perdeu: false };
    var ZC = placa ? .13 : 0, DIST = 7;

    function desenhar(t) {           // t = segundos desde a abertura
      var px = Math.round(cv.clientWidth * Math.min(window.devicePixelRatio || 1, 2));
      if (!px) return;
      if (px !== tam) { cv.width = cv.height = tam = px; }
      gl.viewport(0, 0, px, px); gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
      var giro = (1 - sai(t / 1.7)) * (placa ? -3.4 : -1.15), junta = mola((t - (placa ? .55 : .25)) / 1.25), falta = 1 - junta;
      var respira = calmo ? 0 : S.vivo * prende((t - 1.6) / 1.5, 0, 1);
      var ry = -.40 + giro + S.ay + S.dx + Math.sin(t * .55) * .20 * respira;
      var rx = .17 + S.ax + S.dy + Math.sin(t * .41 + 1) * .06 * respira;
      var M3 = rot(rx, ry, 0), cresce = placa ? prende(sai((t - .5) / .5), .001, 1) : 1;
      gl.uniform4f(U.cam, DIST, DIST / (placa ? 1.86 : 1.42), 3, 12);
      gl.uniform1f(U.dist, DIST); gl.uniform2f(U.hz, D.hz[0], D.hz[1]); gl.uniform1i(U.alt, 0);
      gl.uniform1f(U.som, prende(1 - Math.abs(falta) * 3, 0, 1));
      function peca(i, x, y, z, cor, mat, bojo) {
        gl.uniform1f(U.bojo, bojo);
        gl.uniformMatrix3fv(U.R, false, i === 2 ? M3 : M3.map(function (v) { return v * cresce; }));
        gl.uniform3f(U.off, x, y, z + ZC); gl.uniform3fv(U.cor, cor); gl.uniform4fv(U.mat, mat);
        gl.drawElements(gl.TRIANGLES, D.partes[i][1], gl.UNSIGNED_SHORT, D.partes[i][0] * 2);
      }
      var some = placa ? 1 : prende(t / .35, 0, 1);
      cv.style.opacity = some;
      if (!placa || t > .55) {
        peca(0, 0, falta * .55, Math.abs(falta) * 1.5, [.60, .006, .022], [.16, .05, 1, 90], .20);
        peca(1, falta * .9, 0, Math.max(falta, 0) * .9, [.86, .845, .82], [.22, .045, .8, 60], .16);
      }
      if (placa) peca(2, 0, 0, 0, [.0075, .0055, .0105], [.26, .05, .8, 50], .17);
    }

    function quadro(agora) {
      S.raf = 0;
      if (!S.vista || S.perdeu || document.hidden) { S.ult = 0; return; }
      if (!S.t0) S.t0 = agora;
      var t = (agora - S.t0) / 1000;
      if (S.ult && t > 2.2 && !S.puxa && agora - S.ult < 30) { S.raf = requestAnimationFrame(quadro); return; }   // parado: ~30 quadros/s
      var dt = S.ult ? Math.min((agora - S.ult) / 1000, .1) : .016; S.ult = agora;
      var k = 1 - Math.exp(-dt * 5);
      S.ax += (S.my - S.ax) * k; S.ay += (S.mx - S.ay) * k;
      if (!S.puxa) { var k2 = 1 - Math.exp(-dt * 2.6); S.dx -= S.dx * k2; S.dy -= S.dy * k2; }
      // descansa depois de 25 s sem ninguem mexer (poupa bateria)
      var quieto = agora - S.acao > 25000; S.vivo += ((quieto ? 0 : 1) - S.vivo) * (1 - Math.exp(-dt * 1.2));
      desenhar(t);
      if (quieto && S.vivo < .004) { S.dorme = true; return; }
      S.raf = requestAnimationFrame(quadro);
    }
    function acorda() { S.acao = performance.now(); S.dorme = false; if (!S.raf && !calmo) S.raf = requestAnimationFrame(quadro); }

    cv.style.cssText = "position:absolute;left:0;top:0;width:100%;height:100%;display:block;touch-action:pan-y;cursor:grab";
    el.appendChild(cv); el.classList.add("on");
    cv.addEventListener("webglcontextlost", function (e) { e.preventDefault(); S.perdeu = true; el.classList.remove("on"); cv.style.display = "none"; });

    if (calmo) { desenhar(99); addEventListener("resize", function () { desenhar(99); }); return; }

    if (mouse) addEventListener("mousemove", function (e) {
      if (!S.vista) return;
      var r = cv.getBoundingClientRect();
      S.mx = prende((e.clientX - r.left - r.width / 2) / innerWidth * 1.1, -.55, .75) + .12;
      S.my = prende((e.clientY - r.top - r.height / 2) / innerHeight * .6, -.3, .35);
      acorda();
    }, { passive: true });
    else addEventListener("scroll", function () {      // celular: gira junto com a rolagem
      if (!S.vista) return;
      var r = cv.getBoundingClientRect(), f = (r.top + r.height / 2) / innerHeight - (placa ? .4 : .5);
      S.mx = prende(-f * 1.5, -.7, .8); S.my = prende(-f * .35, -.2, .2);
      acorda();
    }, { passive: true });

    cv.addEventListener("pointerdown", function (e) { S.puxa = [e.clientX - S.dx * 110, e.clientY - S.dy * 160]; try { cv.setPointerCapture(e.pointerId); } catch (x) {} cv.style.cursor = "grabbing"; acorda(); });
    cv.addEventListener("pointermove", function (e) { if (!S.puxa) return; S.dx = prende((e.clientX - S.puxa[0]) / 110, -1.1, 1.5); S.dy = prende((e.clientY - S.puxa[1]) / 160, -.6, .5); acorda(); });
    ["pointerup", "pointercancel"].forEach(function (n) { cv.addEventListener(n, function () { S.puxa = null; cv.style.cursor = "grab"; }); });

    new IntersectionObserver(function (l) { S.vista = l[l.length - 1].isIntersecting; if (S.vista) acorda(); }, { threshold: placa ? .05 : .3 }).observe(el);
    document.addEventListener("visibilitychange", function () { if (!document.hidden && S.vista) acorda(); });
    el._logo3d = desenhar;
  }

  function ligar() { alvos.forEach(function (el) { try { montar(el); } catch (e) {} }); }
  if (document.readyState === "complete") ligar(); else addEventListener("load", ligar);
})();
