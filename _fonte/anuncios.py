# Gera as PÁGINAS DE ANÚNCIO (destino dos anúncios da Meta): página curta com mini formulário
# de toques; as respostas só montam a mensagem do WhatsApp (nada fica guardado no site).
# Uso: python3 -I anuncios.py <pasta do site publicado> <pasta de saída>
import os, re, sys, json, html

LIVE, OUT = sys.argv[1], sys.argv[2]
def rd(p): return open(p, encoding='utf-8').read()
def esc(t): return html.escape(t, quote=True)

live = rd(os.path.join(LIVE, 'index.html'))
STYLE = live[live.index('<style>') + 7: live.index('</style>')]
FONTS = re.search(r'(<link href="https://fonts\.googleapis\.com/css2[^"]*" rel="stylesheet">)', live).group(1)
TRACK = rd(os.path.join(LIVE, '_fonte', 'tracking.js'))
WA_PATH = re.search(r'<svg aria-hidden="true" width="\d+" height="\d+" viewBox="0 0 24 24" fill="#FFFFFF">(<path d="M17\.472[^>]*/>)</svg>', live).group(1)
WA_SVG = '<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="#FFFFFF">' + WA_PATH + '</svg>'
FONE = '5568999993427'

PAGINAS = [
{
 'slug': 'inss-negado',
 'title': 'Benefício negado pelo INSS — Matheus Silva Advogado · OAB/AC 5292',
 'desc': 'Benefício negado pelo INSS: responda três perguntas rápidas e fale com o advogado pelo WhatsApp.',
 'kicker': 'Benefício negado pelo INSS',
 'h1': 'O INSS negou o benefício?', 'h1b': 'Conte em 3 toques.',
 'sub': 'Responda três perguntas rápidas. As respostas já vão escritas na mensagem, e o Dr. Matheus lê sabendo do que se trata.',
 'abre': 'Olá Dr. Matheus, vim pelo anúncio sobre benefício negado pelo INSS.',
 'perguntas': [
   {'rotulo': 'Benefício', 'texto': 'Qual benefício foi negado?', 'opcoes': [
       'Auxílio por incapacidade (auxílio-doença)', 'BPC/LOAS', 'Aposentadoria', 'Pensão por morte', 'Salário-maternidade', 'Outro benefício']},
   {'rotulo': 'Resposta do INSS', 'texto': 'O INSS já respondeu negando o pedido?', 'opcoes': [
       'Sim, e tenho a carta de indeferimento', 'Sim, mas não tenho a carta', 'Ainda não saiu a resposta']},
   {'rotulo': 'Quando foi negado', 'texto': 'Há quanto tempo saiu a negativa?', 'opcoes': [
       'Há menos de 30 dias', 'Entre 1 e 6 meses', 'Há mais de 6 meses', 'Não sei dizer']},
 ],
 'depois': [
   ('Você envia a mensagem', 'Ela já chega com as suas respostas. Não precisa escrever tudo de novo.'),
   ('Pedimos a carta do INSS', 'Pode ser foto. Sem a carta, explicamos como baixar no Meu INSS.'),
   ('O Dr. Matheus analisa', 'E diz qual é o caminho no seu caso: recurso ou Justiça.'),
 ],
},
]

JS = r'''
(function () {
  var C = window.FICHA, r = [], passo = 0, nome = "";
  var $ = function (id) { return document.getElementById(id); };
  function msg() {
    var l = [C.abre, ""];
    C.perguntas.forEach(function (p, i) { if (r[i]) l.push(p.rotulo + ": " + r[i]); });
    if (nome.trim()) l.push("Nome: " + nome.trim().slice(0, 60));
    return l.join("\n");
  }
  function desenha() {
    var n = C.perguntas.length, fim = passo >= n;
    $("f-prog").style.width = Math.round((Math.min(passo, n) / n) * 100) + "%";
    $("f-cont").textContent = fim ? "Pronto" : "Pergunta " + (passo + 1) + " de " + n;
    $("f-volta").style.visibility = passo > 0 ? "visible" : "hidden";
    $("f-perg").hidden = fim; $("f-fim").hidden = !fim;
    if (!fim) {
      var p = C.perguntas[passo];
      $("f-titulo").textContent = p.texto;
      var box = $("f-ops"); box.innerHTML = "";
      p.opcoes.forEach(function (o) {
        var b = document.createElement("button");
        b.type = "button"; b.className = "op" + (r[passo] === o ? " on" : ""); b.textContent = o;
        b.onclick = function () { r[passo] = o; passo++; desenha(); };
        box.appendChild(b);
      });
      $("f-perg").classList.remove("swap"); void $("f-perg").offsetWidth; $("f-perg").classList.add("swap");
    } else {
      $("f-previa").textContent = msg();
      $("f-wa").setAttribute("href", "https://wa.me/" + C.fone + "?text=" + encodeURIComponent(msg()));
    }
  }
  $("f-volta").onclick = function () { if (passo > 0) { passo--; desenha(); } };
  $("f-nome").oninput = function () { nome = this.value; desenha(); };
  desenha();
})();
'''

CSS = '''
.op{display:block;width:100%;text-align:left;border:2px solid #E6D9C2;background:#FFFDF9;color:#1A1A1A;font-family:'DM Sans',system-ui,sans-serif;font-weight:700;font-size:17px;line-height:1.35;padding:16px 18px;border-radius:16px;cursor:pointer;min-height:56px;box-sizing:border-box;transition:border-color .15s,background-color .15s}
.op:hover,.op:focus-visible{border-color:#C8102E;outline:none}
.op.on{border-color:#C8102E;background:#FBE3E6}
#f-nome{width:100%;box-sizing:border-box;border:2px solid #E6D9C2;background:#FFFDF9;border-radius:14px;padding:14px 16px;font:inherit;font-size:17px;color:#1A1A1A;min-height:52px}
#f-nome:focus{border-color:#C8102E;outline:none}
[hidden]{display:none !important}
@media (max-width:640px){.ficha{padding:26px 20px !important}}
'''

def pagina(p):
    url = 'https://matheussilvaadv.com.br/' + p['slug']
    cfg = {'fone': FONE, 'abre': p['abre'], 'perguntas': p['perguntas']}
    depois = ''.join(f'''
      <li style="display:flex;gap:14px;align-items:flex-start">
        <span style="flex:none;width:34px;height:34px;border-radius:50%;background:#C8102E;color:#FFFFFF;font-family:Montserrat,sans-serif;font-weight:800;font-size:16px;display:flex;align-items:center;justify-content:center">{i}</span>
        <span style="display:flex;flex-direction:column;gap:2px"><strong style="font-family:Montserrat,sans-serif;font-size:17px">{esc(t)}</strong><span style="font-size:15px;line-height:1.5;color:#B8B5AE">{esc(x)}</span></span>
      </li>''' for i, (t, x) in enumerate(p['depois'], 1))
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(p['title'])}</title>
<meta name="description" content="{esc(p['desc'])}">
<meta name="robots" content="noindex">
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#1A1A1A">
<meta property="og:type" content="website">
<meta property="og:locale" content="pt_BR">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{esc(p['h1'] + ' ' + p['h1b'])}">
<meta property="og:description" content="{esc(p['desc'])}">
<meta property="og:image" content="https://matheussilvaadv.com.br/assets/og.jpg">
<link rel="icon" type="image/png" href="assets/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
{FONTS}
<style>{STYLE}{CSS}</style>
</head>
<body>
<div style="background:#F5EBD9;color:#1A1A1A;font-family:'DM Sans',system-ui,sans-serif;padding:20px 0 40px;overflow-x:hidden">
<div style="max-width:760px;margin:0 auto;padding:0 16px;display:flex;flex-direction:column;gap:16px">

  <header class="in" style="background:#FFFDF9;border-radius:20px;padding:12px 14px;display:flex;align-items:center;justify-content:space-between;gap:12px">
    <a href="./" style="display:flex;align-items:center;gap:12px;text-decoration:none;color:#1A1A1A">
      <img src="assets/logo-ms.jpg" alt="" width="46" height="46" style="width:46px;height:46px;border-radius:12px;object-fit:contain;background:#0A0510;padding:5px;box-sizing:border-box">
      <span style="display:flex;flex-direction:column;line-height:1.2">
        <span style="font-family:Montserrat,sans-serif;font-weight:800;font-size:17px">Matheus Silva</span>
        <span style="font-size:13px;color:#5A5248">Advogado · OAB/AC 5292</span>
      </span>
    </a>
    <a href="https://maps.app.goo.gl/Q7Zaa8nAwU2fWV8r9?g_st=ac" target="_blank" rel="noopener" style="display:inline-flex;align-items:center;gap:8px;text-decoration:none;color:#1A1A1A;font-size:13px;line-height:1.25">
      <strong style="font-family:Montserrat,sans-serif;font-size:20px;font-weight:900">5,0</strong>
      <span style="display:flex;flex-direction:column"><span style="color:#E3A008;font-size:13px">★★★★★</span><span>no Google</span></span>
    </a>
  </header>

  <section class="in ficha" style="background:#FFFDF9;border-radius:28px;padding:40px;display:flex;flex-direction:column;gap:18px;box-sizing:border-box">
    <span style="align-self:flex-start;background:#FBE3E6;color:#A50D26;font-weight:700;font-size:14px;padding:8px 14px;border-radius:999px">{esc(p['kicker'])}</span>
    <h1 class="h1" style="margin:0;font-family:Montserrat,sans-serif;font-weight:900;font-size:44px;line-height:1.06;letter-spacing:-.02em">{esc(p['h1'])}<br><span style="color:#C8102E">{esc(p['h1b'])}</span></h1>
    <p class="sub" style="margin:0;font-size:18px;line-height:1.55;color:#4A443C">{esc(p['sub'])}</p>

    <div style="background:#FAF3E7;border-radius:22px;padding:22px;display:flex;flex-direction:column;gap:16px">
      <div style="display:flex;align-items:center;justify-content:space-between;gap:12px">
        <strong id="f-cont" style="font-size:14px;color:#A50D26;letter-spacing:.06em;text-transform:uppercase"></strong>
        <button id="f-volta" type="button" style="border:none;background:transparent;color:#5A5248;font-weight:700;font-size:15px;cursor:pointer;padding:8px 4px;min-height:44px">← Voltar</button>
      </div>
      <div style="height:6px;border-radius:3px;background:#E6D9C2;overflow:hidden"><div id="f-prog" style="height:100%;width:0;background:#C8102E;border-radius:3px;transition:width .35s ease"></div></div>

      <div id="f-perg" style="display:flex;flex-direction:column;gap:12px">
        <h2 id="f-titulo" style="margin:4px 0 2px;font-family:Montserrat,sans-serif;font-weight:800;font-size:23px;line-height:1.25"></h2>
        <div id="f-ops" style="display:flex;flex-direction:column;gap:10px"></div>
      </div>

      <div id="f-fim" hidden style="display:flex;flex-direction:column;gap:14px">
        <h2 style="margin:4px 0 0;font-family:Montserrat,sans-serif;font-weight:800;font-size:23px;line-height:1.25">Sua mensagem está pronta.</h2>
        <label for="f-nome" style="font-weight:700;font-size:15px">Seu nome <span style="font-weight:400;color:#6B6358">(se quiser)</span></label>
        <input id="f-nome" type="text" autocomplete="given-name" maxlength="60" placeholder="Como podemos chamar você?">
        <div style="background:#E7F8EC;border-radius:16px 16px 16px 4px;padding:14px 16px;font-size:15px;line-height:1.5;color:#1A1A1A;white-space:pre-wrap" id="f-previa"></div>
        <a id="f-wa" class="wa sheen" href="https://wa.me/{FONE}" data-evento="Anúncio · {p['slug']}" target="_blank" rel="noopener" style="background:#25D366;color:#052E16;text-decoration:none;font-weight:800;font-size:18px;padding:18px 26px;border-radius:999px;display:flex;align-items:center;justify-content:center;gap:10px;min-height:56px;box-sizing:border-box;box-shadow:0 12px 30px rgba(37,211,102,.35)">{WA_SVG}<span>Enviar no WhatsApp</span></a>
      </div>
    </div>
    <span style="font-size:13px;line-height:1.5;color:#6B6358">As respostas não ficam guardadas no site: servem só para montar a mensagem que você mesmo envia.</span>
  </section>

  <section class="bloco rv" style="background:#1A1A1A;color:#FFFFFF;border-radius:28px;padding:36px;display:flex;flex-direction:column;gap:20px">
    <div style="display:flex;align-items:center;gap:14px">
      <img src="assets/retrato-poster.jpg" alt="Dr. Matheus Silva" width="58" height="58" style="width:58px;height:58px;border-radius:50%;object-fit:cover;object-position:50% 20%;border:3px solid #C8102E">
      <span style="display:flex;flex-direction:column;line-height:1.3"><strong style="font-family:Montserrat,sans-serif;font-size:17px">Dr. Matheus Silva</strong><span style="font-size:14px;color:#B8B5AE">Atendimento pelo WhatsApp · Rio Branco/AC</span></span>
    </div>
    <h2 style="margin:0;font-family:Montserrat,sans-serif;font-weight:800;font-size:22px;line-height:1.3">O que acontece depois</h2>
    <ol style="margin:0;padding:0;list-style:none;display:flex;flex-direction:column;gap:16px">{depois}
    </ol>
  </section>

  <footer style="background:#FFFDF9;border-radius:20px;padding:24px 28px;display:flex;flex-direction:column;gap:12px;font-size:13px;line-height:1.6;color:#5A5248">
    <span><strong style="color:#1A1A1A">Matheus Silva – Sociedade Individual de Advocacia</strong><br>CNPJ 55.499.593/0001-74 · OAB/AC 5292 · <a href="./">Site do escritório</a></span>
    <span>Atendimento presencial com hora marcada: Escritório Corporativo da OAB/AC · Alameda Min. Miguel Ferrante, 450 · Portal da Amazônia · Rio Branco/AC · CEP 69915-632</span>
    <span>Conteúdo informativo, nos termos do Provimento 205/2021 da OAB. Cada caso é analisado individualmente; não há promessa de resultado. · <a href="privacidade.html">Política de privacidade</a> · <a href="#" onclick="preferenciasCookies();return false">Preferências de cookies</a></span>
  </footer>
</div>
</div>
<script>window.ORIGEM_PAGINA = "anuncio-{p['slug']}"; window.FICHA = {json.dumps(cfg, ensure_ascii=False)};</script>
<script>{JS}</script>
<script>
{TRACK}
</script>
</body>
</html>
'''

os.makedirs(OUT, exist_ok=True)
for p in PAGINAS:
    fn = os.path.join(OUT, p['slug'] + '.html')
    open(fn, 'w', encoding='utf-8').write(pagina(p))
    print('ok', fn)
