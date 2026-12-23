# Fonte do site matheussilvaadv.com.br

Esta pasta guarda os arquivos que GERAM as páginas do site. A pasta começa com "_" e por isso o GitHub Pages não a publica.

## Como montar o ambiente (num chat novo do Claude)
```
git clone https://github.com/matheusadvac-svg/matheussilvaadv.git live
mkdir -p build site/project
cp live/_fonte/*.py live/_fonte/*.js live/_fonte/*.html build/   # scripts e moldes
mv build/*.dc.html site/project/ && cp live/_fonte/canvas.json site/project/
mkdir -p build/site && cp -r live/assets live/CNAME build/site/
```
- `build/build2.py` gera `index.html`, `empresas.html` e `privacidade.html` a partir de `site/project/*.dc.html` (telas do Claude Design) + `head.html`, `app.js`, `empresas.js`, `site_block.html`, `tracking.js`.
- `build2.py` também gera `trabalhe-conosco.html` (tela `Trabalhe.dc.html` + `trabalhe.js`, sem o assistente virtual): vagas, etapas da seleção e a ficha do candidato (interativa: uma pergunta por vez, prévia da mensagem no fim, sem emoji porque o WhatsApp do computador troca por "�"), que só monta a mensagem e abre o WhatsApp. A 1ª linha "FICHA DE CANDIDATO" é lida pelo robô (simulador.js do middleware), que leva o lead direto ao funil PROCESSO SELETIVO → Triagem. Link no topo da página inicial (faixa fina acima do menu, desde 29/10/2026) e no rodapé. Link de WhatsApp com `data-candidato` não conta como Lead no Pixel (vira o evento "Candidatura").
- `build2.py` também gera `trilha-estagio.html` (tela `Trilha.dc.html` + `trilha.js`, noindex, sem assistente): 9 módulos de estudo do estágio + quiz. O quiz abre só pelo link pessoal `?t=TOKEN` que o robô manda no WhatsApp; as perguntas são sorteadas e corrigidas no middleware (`selecao.js` / `selecao-quiz.js`, rotas `/selecao/quiz`). A ficha de `trabalhe-conosco` consulta `/selecao/inscricoes` e mostra "inscrições encerradas" quando o Dr. Matheus fecha no painel `/selecao/painel`.
- `build/campanhas.py` gera as 18 páginas de guia/campanha. O conteúdo fica em `campanhas.py` (bagagem, overbooking, passageiro-especial, salario-maternidade), em `paginas_novas.py` (os outros 9 temas) e em `paginas_empresas.py` (empresa-processada, advocacia-preventiva e as 3 páginas de área para o Google: advogado-trabalhista/inss/consumidor-rio-branco). Ele lê o estilo de `live/index.html`.
  - Opções do molde: `sem_avaliacoes`, `checklist`, `relacionados` (cartões "Leia também"), `docs_titulo`, `passos_titulo`, `faixa_h2`, `faixa_txt`. Os guias antigos ganham "Leia também" automaticamente (página da área + 2 guias vizinhos).
  - Toda página sai com FAQPage + BreadcrumbList (dados estruturados). O `build2.py` põe FAQPage na página inicial a partir da seção "Dúvidas".
- `anuncios.py` gera as PÁGINAS DE ANÚNCIO (destino dos anúncios da Meta, desde 30/11/2026): página curta, `noindex`, fora do sitemap, sem assistente e sem botão de WhatsApp solto. Tem um mini formulário de toques (uma pergunta por vez); as respostas só montam a mensagem do WhatsApp, nada fica guardado. Existe para acabar com o clique acidental dos anúncios que abriam o WhatsApp direto. Primeira página: `inss-negado.html`. Rodar: `python3 -I _fonte/anuncios.py <pasta do site> <pasta de saída>` e copiar o `.html` para a raiz. A 1ª linha da mensagem ("vim pelo anúncio sobre ...") e a etiqueta `[site · anuncio-<slug> · origem]` identificam a campanha para o robô.
- Rodar sempre com `python3 -I build/build2.py` e `python3 -I build/campanhas.py`; a saída vai para `build/site/`.

## Logo em 3D (23/12/2026)
- `assets/logo3d.js` (cerca de 35 KB comprimido, WebGL puro, sem biblioteca) desenha a logo MS em 3D em todo elemento com `data-logo3d`: `placa` (placa preta, topo da página) ou `solta` (só o MS, seção "O escritório"). Sem WebGL aparece a imagem que está dentro do elemento; com "reduzir movimento" fica parada.
- É gerado: `python3 malha.py logo3d.src.js ../../assets/logo3d.js` dentro de `_fonte/logo3d/` (precisa de `shapely`, `triangle`, `numpy`). O traçado foi conferido sobre `logo-5x.png`. Cores, luz e movimento ficam em `logo3d.src.js`.
- O `build2.py` põe o script sozinho em qualquer página que tenha `data-logo3d`.

## Publicar
- Desde 20/10/2026 o Claude pode publicar direto pelo git (repositório anexado à sessão): `git commit` + `git push` na `main`. O GitHub Pages publica em 1 a 3 minutos.
- O conhecimento do assistente do site (`site-conhecimento.json`, no repositório guias-clientes) é gerado a partir destes guias: página nova de guia → regerar e publicar lá também.

## Regras
- Pixel da Meta 1374737941406426 e GA4 G-0XJ03T0HMW estão em `tracking.js` (só carregam após "Aceitar" cookies).
- Google Ads (desde 10/12/2026): `tracking.js` também configura a conta AW-383203253 e dispara a conversão "Botão Whatsapp" (AW-383203253/0IpvCN6PkKsYELXv3LYB) em todo clique de WhatsApp que conta como Lead (candidato a vaga não conta). Usa o mesmo carregador do GA4, então só mede quem aceitou os cookies. Aplicado direto nas páginas já geradas por substituição de texto; os próximos builds já saem com isso.
- Toda página nova: incluir no `sitemap.xml`, ligar no bloco "Guias rápidos" (Site.dc.html) e no campo `guias` da situação.
- Compliance OAB (Provimento 205/2021): sem promessa de resultado, sem preços, sem superlativos; julgados só depois do verificador de jurisprudência.
- Nunca apagar: `CNAME`, `google23c7663a8cb7f4c7.html`.
- **Área da equipe:** link discreto "Área da equipe" no rodapé (ao lado de "Preferências de cookies", injetado por `build2.py` e `campanhas.py`) leva a `equipe.html`, que só redireciona para o portal da equipe (serviço `guias-clientes` no Railway, rota `/equipe/`). Destino atual: `https://equipe.matheussilvaadv.com.br/` (domínio do serviço no Railway, DNS no registro.br desde 22/10/2026). `robots.txt` bloqueia `/equipe`; a página é `noindex` e não entra no sitemap.
