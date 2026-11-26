#!/usr/bin/env python3
"""Gera os slides PNG (1080x1350) de um carrossel P3C a partir de um spec.json.

Uso: python3 modelo/render.py posts/AAAA-MM-DD-tema/spec.json
Saida: 01.png, 02.png ... na mesma pasta do spec.

Tipos de slide (campo "tipo"):
  capa     {quadro, titulo}            titulo aceita *destaque*
  texto    {paragrafos:[...]}          aceita **negrito**
  item     {num, titulo, paragrafos}
  dado     {numero, legenda, fonte}    numero grande de pesquisa
  recorte  {veiculo, data, manchete, citacao?}   manchete RECRIADA, nunca print
  camada   {camada: Origem|Formato|Excesso, titulo, paragrafos}
  fecho    {aforismo, cta?, fonte?}
"""
import html, json, re, sys, pathlib
from playwright.sync_api import sync_playwright

MODELO = pathlib.Path(__file__).resolve().parent

CSS = """
@font-face{font-family:M;src:url(montserrat-latin.woff2) format("woff2");font-weight:400 800;unicode-range:U+0000-00FF,U+2000-206F}
@font-face{font-family:M;src:url(montserrat-latin-ext.woff2) format("woff2");font-weight:400 800}
*{margin:0;box-sizing:border-box}
body{width:1080px;height:1350px;overflow:hidden;font-family:M,sans-serif;-webkit-font-smoothing:antialiased}
.s{width:1080px;height:1350px;position:relative;padding:110px 96px;display:flex;flex-direction:column}
.dark{background:#082F29;color:#F7F7F2}.light{background:#F7F7F2;color:#082F29}
.eb{font-size:26px;font-weight:700;letter-spacing:.2em;text-transform:uppercase;color:#5BA461}
.capa h1{font-size:96px;line-height:1.05;font-weight:800;margin-top:auto;letter-spacing:-.01em}
.capa h1 em,.fecho h1 em{font-style:normal;color:#5BA461}
.swipe{margin-top:56px;margin-bottom:90px;font-size:28px;font-weight:600;color:#9FD3A6;letter-spacing:.06em}
.foot{position:absolute;left:96px;right:96px;bottom:64px;display:flex;justify-content:space-between;font-size:22px;font-weight:600;letter-spacing:.14em;text-transform:uppercase}
.light .foot{color:#3C493F;opacity:.75}.dark .foot{color:#9FD3A6;opacity:.8}
.bar{position:absolute;left:0;top:0;height:14px;background:#5BA461}
.txt p{font-size:52px;line-height:1.3;font-weight:600;color:#082F29}
.txt p+p{margin-top:52px;font-weight:500;color:#3C493F;font-size:46px}
b{color:#276B48;font-weight:800}
.num{font-size:200px;font-weight:800;line-height:.9;color:#5BA461;letter-spacing:-.04em}
.item h2,.camada h2{font-size:70px;line-height:1.08;font-weight:800;margin:40px 0 52px;color:#082F29}
.item p,.camada p{font-size:43px;line-height:1.38;font-weight:500;color:#3C493F}
.item p+p,.camada p+p{margin-top:28px}
.rule{width:120px;height:10px;background:#276B48;border-radius:5px;margin-bottom:56px}
.big{font-size:230px;font-weight:800;line-height:.95;color:#276B48;letter-spacing:-.04em;margin-top:auto}
.leg{font-size:50px;line-height:1.28;font-weight:600;margin-top:40px}
.src{font-size:26px;font-weight:600;color:#3C493F;opacity:.8;margin-top:48px;letter-spacing:.02em}
.recorte{justify-content:center}
.clip{background:#fff;border:2px solid #D9DDD5;box-shadow:0 18px 40px rgba(8,47,41,.12);padding:64px 60px;transform:rotate(-1.2deg)}
.clip .tag{display:inline-block;background:#082F29;color:#F7F7F2;font-size:22px;font-weight:700;letter-spacing:.18em;text-transform:uppercase;padding:10px 18px;margin-bottom:36px}
.clip h2{font-size:58px;line-height:1.15;font-weight:800;color:#082F29}
.clip q{display:block;font-size:38px;line-height:1.4;font-weight:500;color:#3C493F;margin-top:36px;padding-left:28px;border-left:8px solid #5BA461}
.clip .meta{margin-top:40px;font-size:26px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#276B48}
.clip .obs{margin-top:10px;font-size:20px;font-weight:500;color:#3C493F;opacity:.7}
.chip{align-self:flex-start;font-size:30px;font-weight:800;letter-spacing:.16em;text-transform:uppercase;padding:14px 28px;border-radius:40px;color:#F7F7F2}
.fecho h1{font-size:74px;line-height:1.12;font-weight:800;color:#082F29;margin-top:30px}
.cta{margin-top:60px;align-self:flex-start;background:#082F29;color:#F7F7F2;font-size:36px;font-weight:700;padding:26px 44px;border-radius:60px}
.logo{margin-top:auto;width:420px}
.stack{position:absolute;right:96px;top:120px;display:flex;flex-direction:column;gap:14px;align-items:flex-end}
.stack i{display:block;height:22px;border-radius:11px}
"""

CORES_CAMADA = {"origem": "#5BA461", "formato": "#276B48", "excesso": "#082F29"}


def fmt(t):
    t = html.escape(t)
    t = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", t)
    t = re.sub(r"\*(.+?)\*", r"<em>\1</em>", t)
    return t


def ps(lista):
    return "".join(f"<p>{fmt(p)}</p>" for p in lista)


def slide(s, i, n, quadro):
    tipo = s["tipo"]
    foot = f'<div class="foot"><span>{html.escape(quadro)}</span><span>{i}/{n}</span></div>'
    bar = f'<div class="bar" style="width:{round(1080*i/n)}px"></div>'
    if tipo == "capa":
        return (f'<div class="s dark capa"><div class="eb">{html.escape(quadro)}</div>'
                '<div class="stack"><i style="width:220px;background:#5BA461"></i><i style="width:260px;background:#276B48"></i><i style="width:300px;background:#1E5A3E"></i></div>'
                f'<h1>{fmt(s["titulo"])}</h1><div class="swipe">Deslize para ler</div>{foot}</div>')
    if tipo == "texto":
        return f'<div class="s light txt">{bar}<div class="rule" style="margin-top:auto"></div>{ps(s["paragrafos"])}<div style="margin-top:auto"></div>{foot}</div>'
    if tipo == "item":
        return (f'<div class="s light item">{bar}<div class="num" style="margin-top:auto">{html.escape(str(s["num"]))}</div>'
                f'<h2>{fmt(s["titulo"])}</h2>{ps(s["paragrafos"])}<div style="margin-top:auto"></div>{foot}</div>')
    if tipo == "dado":
        return (f'<div class="s light">{bar}<div class="big">{html.escape(s["numero"])}</div>'
                f'<div class="leg">{fmt(s["legenda"])}</div><div class="src">Fonte: {html.escape(s["fonte"])}</div>'
                f'<div style="margin-top:auto"></div>{foot}</div>')
    if tipo == "recorte":
        cit = f'<q>{fmt(s["citacao"])}</q>' if s.get("citacao") else ""
        return (f'<div class="s light recorte">{bar}<div class="clip"><span class="tag">Aconteceu esta semana</span>'
                f'<h2>{fmt(s["manchete"])}</h2>{cit}<div class="meta">{html.escape(s["veiculo"])} · {html.escape(s["data"])}</div>'
                f'<div class="obs">Resumo da P3C a partir da matéria. Link na legenda.</div></div>{foot}</div>')
    if tipo == "camada":
        c = s["camada"]
        return (f'<div class="s light camada">{bar}<div class="chip" style="margin-top:auto;background:{CORES_CAMADA[c.lower()]}">{html.escape(c)}</div>'
                f'<h2>{fmt(s["titulo"])}</h2>{ps(s["paragrafos"])}<div style="margin-top:auto"></div>{foot}</div>')
    if tipo == "fecho":
        cta = f'<div class="cta">{html.escape(s["cta"])}</div>' if s.get("cta") else ""
        src = f'<div class="src">Fonte: {html.escape(s["fonte"])}</div>' if s.get("fonte") else ""
        return (f'<div class="s light fecho">{bar}<div class="eb" style="margin-top:120px">Psicologia das Três Camadas</div>'
                f'<h1>{fmt(s["aforismo"])}</h1>{cta}{src}<img class="logo" src="logo.png">{foot}</div>')
    raise ValueError(f"tipo desconhecido: {tipo}")


def main(spec_path):
    spec_path = pathlib.Path(spec_path).resolve()
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    slides = spec["slides"]
    n = len(slides)
    assert 3 <= n <= 10, "carrossel deve ter de 3 a 10 slides"
    out = spec_path.parent
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        for i, s in enumerate(slides, 1):
            tmp = MODELO / f"_tmp_{i}.html"
            tmp.write_text(f'<!doctype html><meta charset="utf-8"><style>{CSS}</style>{slide(s, i, n, spec["quadro"])}', encoding="utf-8")
            pg.goto(tmp.as_uri())
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(200)
            over = pg.evaluate("[...document.querySelectorAll('.s')].some(e=>e.scrollHeight>e.clientHeight+2)")
            if over:
                print(f"AVISO: slide {i} com texto transbordando; encurte o texto")
            pg.screenshot(path=str(out / f"{i:02d}.png"))
            tmp.unlink()
        b.close()
    print(f"{n} slides gerados em {out}")


if __name__ == "__main__":
    main(sys.argv[1])
