#!/usr/bin/env python3
"""PROPOSTA v2: uma linguagem visual própria para cada um dos 9 estilos.
Mesmo texto dos casos de teste, mesma paleta e mesma fonte da marca.
Não altera o modelo oficial (modelo/render.py).
Uso: python3 teste/estilos_v2.py  -> teste/v2/<estilo>/01.png ...
"""
import html, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "modelo"))
import render  # noqa: E402
from render import fmt, ps, MODELO  # noqa: E402
from playwright.sync_api import sync_playwright

T = pathlib.Path(__file__).resolve().parent
CASOS = T / "casos"
OUT = T / "v2"
RODAPE = "Origem | Formato | Excesso"
LORA = (T / "v2" / "Lora-Variable.ttf").as_uri()
LORAI = (T / "v2" / "Lora-Italic-Variable.ttf").as_uri()

ICON = {
    "caderno": '<rect x="5" y="3" width="14" height="18" rx="2"/><path d="M9 3v18M12 8h4M12 12h4"/>',
    "raio": '<path d="M13 2 4 14h7l-1 8 9-12h-7z"/>',
    "ampulheta": '<path d="M6 2h12M6 22h12M7 2v3l5 7-5 7v3M17 2v3l-5 7 5 7v3"/>',
    "escudo": '<path d="M12 2 4 5v6c0 5 3.5 9 8 11 4.5-2 8-6 8-11V5z"/>',
    "olho": '<path d="M2 12s4-7 10-7 10 7 10 7-4 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
    "pessoas": '<circle cx="9" cy="8" r="3.5"/><path d="M2 21c0-4 3-6.5 7-6.5s7 2.5 7 6.5"/><circle cx="17" cy="9" r="2.8"/><path d="M16 14.6c3.4 0 6 2 6 5.4"/>',
    "calendario": '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    "globo": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3 3 15 0 18M12 3c-3 3-3 15 0 18"/>',
    "marcador": '<path d="M6 3h12v18l-6-4-6 4z"/>',
    "check": '<path d="M4 12l5 5L20 6"/>',
    "x": '<path d="M5 5l14 14M19 5 5 19"/>',
    "loop": '<path d="M17 2l3 3-3 3M20 5H8a4 4 0 0 0-4 4v1M7 22l-3-3 3-3M4 19h12a4 4 0 0 0 4-4v-1"/>',
    "bateria": '<rect x="2" y="7" width="18" height="10" rx="2"/><path d="M22 11v2M5 10v4"/>',
    "estrela": '<path d="M12 3l2.8 5.8 6.2.9-4.5 4.4 1 6.2L12 17.4 6.5 20.3l1-6.2L3 9.7l6.2-.9z"/>',
    "volta": '<path d="M9 14 4 9l5-5M4 9h10a6 6 0 0 1 0 12h-3"/>',
    "folha": '<path d="M5 19c0-9 6-14 15-15-1 9-6 15-15 15zM5 19l7-7"/>',
    "casa": '<path d="M3 11 12 3l9 8M5 9v12h14V9"/>',
    "espelho": '<ellipse cx="12" cy="9" rx="6" ry="7"/><path d="M12 16v5M8 21h8"/>',
    "onda": '<path d="M2 9c3-3 5 3 8 0s5 3 8 0 3-1 4 0M2 15c3-3 5 3 8 0s5 3 8 0 3-1 4 0"/>',
    "balao": '<path d="M4 5h16v11H9l-5 4z"/>',
    "torneira": '<path d="M3 7h10a4 4 0 0 1 4 4v1M3 5v4M9 7V4M7 4h4"/><path d="M17 15c1.2 1.8 1.8 3 1.8 3.8a1.8 1.8 0 0 1-3.6 0c0-.8.6-2 1.8-3.8z"/>',
    "elo": '<path d="M10 14a4 4 0 0 1 0-5.6l3-3a4 4 0 0 1 5.6 5.6l-1.5 1.5M14 10a4 4 0 0 1 0 5.6l-3 3a4 4 0 0 1-5.6-5.6l1.5-1.5"/>',
    "lupa": '<circle cx="11" cy="11" r="7"/><path d="M21 21l-5-5"/>',
    "livro": '<path d="M4 4h6a2 2 0 0 1 2 2v14a2 2 0 0 0-2-2H4zM20 4h-6a2 2 0 0 0-2 2v14a2 2 0 0 1 2-2h6z"/>',
    "mapa": '<path d="M3 6l6-3 6 3 6-3v15l-6 3-6-3-6 3z"/><path d="M9 3v15M15 6v15"/>',
    "seta": '<path d="M5 12h14M13 6l6 6-6 6"/>',
}


def ic(nome, px=64, cor="currentColor", sw=1.8):
    return (f'<svg width="{px}" height="{px}" viewBox="0 0 24 24" fill="none" stroke="{cor}" '
            f'stroke-width="{sw}" stroke-linecap="round" stroke-linejoin="round">{ICON[nome]}</svg>')


CSS = render.CSS + f"""
@font-face{{font-family:L;src:url({LORA}) format("truetype");font-weight:400 700}}
@font-face{{font-family:L;src:url({LORAI}) format("truetype");font-style:italic;font-weight:400 700}}
.lb{{position:absolute;left:96px;top:56px;font-size:22px;font-weight:700;letter-spacing:.18em;text-transform:uppercase}}
/* passo a passo */
.trk{{display:flex;align-items:center;gap:0;margin-top:20px}}
.trk i{{width:46px;height:46px;border-radius:50%;border:4px solid #5BA461;display:flex;align-items:center;justify-content:center;font-style:normal;font-size:22px;font-weight:800;color:#5BA461;background:#F7F7F2}}
.trk i.on{{background:#5BA461;color:#F7F7F2}}
.trk b{{flex:1;height:4px;background:#CFE3D0}}.trk b.on{{background:#5BA461}}
.pcirc{{width:220px;height:220px;border-radius:50%;background:#082F29;color:#9FD3A6;display:flex;align-items:center;justify-content:center;margin-top:auto}}
.ptag{{font-size:26px;font-weight:800;letter-spacing:.2em;color:#5BA461;text-transform:uppercase;margin-top:56px}}
.pt h2{{font-size:72px;line-height:1.06;font-weight:800;margin:18px 0 40px;color:#082F29}}
.pt p{{font-size:42px;line-height:1.38;font-weight:500;color:#3C493F}}
.risco{{margin-top:auto;background:#fff;border:2px solid #D9DDD5;border-radius:18px;padding:48px;font-size:52px;font-weight:700;color:#8A948C;position:relative}}
.risco s{{text-decoration-thickness:6px;text-decoration-color:#082F29}}
.risco small{{display:block;font-size:24px;letter-spacing:.16em;text-transform:uppercase;color:#5BA461;margin-bottom:20px;font-weight:800}}
/* lista */
.ls{{background:#082F29;color:#F7F7F2}}
.ls .big{{position:absolute;right:60px;top:40px;font-size:520px;font-weight:800;line-height:1;color:transparent;-webkit-text-stroke:4px rgba(159,211,166,.35);margin:0}}
.ls .ico{{width:150px;height:150px;border-radius:32px;background:#5BA461;color:#082F29;display:flex;align-items:center;justify-content:center;margin-top:auto}}
.ls h2{{font-size:70px;line-height:1.08;font-weight:800;margin:56px 0 36px;color:#F7F7F2}}
.ls p{{font-size:42px;line-height:1.38;font-weight:500;color:#CFE3D0}}
.ls p b{{color:#9FD3A6}}
.dots{{display:flex;gap:16px;margin-top:56px;margin-bottom:60px}}.dots i{{width:22px;height:22px;border-radius:50%;background:rgba(159,211,166,.3)}}.dots i.on{{background:#9FD3A6;width:60px;border-radius:11px}}
.ls .foot{{color:#9FD3A6;opacity:.8}}
/* storytelling */
.st{{background:#EFE9DC;color:#2A2A24;padding-left:180px}}
.st .linha{{position:absolute;left:110px;top:0;bottom:0;width:3px;background:#C9BFA8}}
.st .marco{{position:absolute;left:96px;width:32px;height:32px;border-radius:50%;background:#5BA461;border:6px solid #EFE9DC;box-shadow:0 0 0 3px #5BA461}}
.st .cap{{font-family:M;font-size:24px;font-weight:800;letter-spacing:.2em;text-transform:uppercase;color:#276B48;margin-top:auto}}
.st p{{font-family:L;font-size:54px;line-height:1.32;margin-top:36px;color:#2A2A24}}
.st p+p{{font-size:44px;font-style:italic;color:#5A5648}}
.st p b{{color:#276B48}}
.st .conf{{border:3px dashed #B49A5A;background:#F6EFD9;padding:22px 28px;border-radius:10px;font-size:36px;font-style:normal;color:#7A6330}}
.st .foot{{left:180px;color:#7A735F}}
.stc{{background:#2A2A24;color:#EFE9DC}}
.stc .aspas{{font-family:L;font-size:420px;line-height:.7;color:#5BA461;margin-top:90px}}
.stc h1{{font-family:L;font-style:italic;font-weight:500;font-size:84px;line-height:1.12;margin-top:auto}}
.stc h1 em{{font-style:italic;color:#9FD3A6}}
.stc .who{{margin-top:48px;margin-bottom:90px;font-size:26px;font-weight:700;letter-spacing:.18em;text-transform:uppercase;color:#9FD3A6}}
.stc .foot{{color:#C9BFA8}}
/* opinião forte */
.op{{background:#5BA461;color:#082F29}}
.op h1{{font-size:128px;line-height:.98;font-weight:800;letter-spacing:-.02em;margin-top:auto;text-transform:uppercase}}
.op h1 em{{font-style:normal;color:#F7F7F2}}
.op .selo{{position:absolute;right:96px;top:110px;width:190px;height:190px;border-radius:50%;border:6px solid #082F29;display:flex;align-items:center;justify-content:center;transform:rotate(-12deg);font-size:28px;font-weight:800;text-align:center;letter-spacing:.08em;line-height:1.1}}
.op .t1{{font-size:78px;line-height:1.08;font-weight:800;margin-top:auto}}
.op .t1 b{{color:#F7F7F2}}
.op .t2{{font-size:44px;line-height:1.35;font-weight:600;margin-top:44px;color:#0E3F36}}
.op .foot{{color:#082F29;opacity:.7}}
.duo{{display:grid;grid-template-columns:1fr 1fr;gap:28px;margin-top:auto;margin-bottom:auto}}
.duo div{{border-radius:24px;padding:48px 40px;min-height:620px}}
.duo .a{{background:rgba(8,47,41,.12)}}.duo .b{{background:#082F29;color:#F7F7F2}}
.duo h4{{font-size:24px;letter-spacing:.18em;text-transform:uppercase;font-weight:800;margin:28px 0}}
.duo p{{font-size:40px;line-height:1.3;font-weight:600}}
.duo .b p b{{color:#9FD3A6}}
.metaf{{margin-top:auto;display:flex;align-items:center;gap:40px}}
/* estudo de caso */
.ec{{background:#F7F7F2;color:#082F29}}
.ec .lb{{color:#276B48}}
.waffle{{display:grid;grid-template-columns:repeat(10,1fr);gap:10px;width:560px;margin-top:auto}}
.waffle i{{aspect-ratio:1;border-radius:6px;background:#DDE6DA}}
.waffle i.on{{background:#276B48}}.waffle i.half{{background:linear-gradient(90deg,#276B48 50%,#DDE6DA 50%)}}
.ecrow{{display:flex;align-items:flex-end;gap:48px}}
.ecbig{{font-size:150px;font-weight:800;line-height:.9;color:#276B48;letter-spacing:-.03em}}
.ecleg{{font-size:44px;line-height:1.28;font-weight:600;margin-top:44px}}
.ecsrc{{font-size:24px;font-weight:600;color:#3C493F;opacity:.8;margin-top:36px;padding-top:20px;border-top:2px solid #D9DDD5}}
.ficha{{margin-top:auto;display:flex;flex-direction:column;gap:30px}}
.ficha div{{display:flex;align-items:center;gap:32px;background:#fff;border:2px solid #E1E6DE;border-radius:20px;padding:30px 36px}}
.ficha span{{font-size:40px;font-weight:700}}.ficha small{{display:block;font-size:26px;font-weight:500;color:#3C493F}}
.ficha svg{{flex:none;color:#276B48}}
.barras{{margin-top:auto;display:flex;flex-direction:column;gap:44px}}
.barra .rot{{font-size:30px;font-weight:700;margin-bottom:14px;display:flex;justify-content:space-between}}
.barra .trilho{{height:70px;background:#E6EBE3;border-radius:14px;overflow:hidden}}
.barra .ench{{height:100%;background:#276B48;border-radius:14px}}
.barra.b2 .ench{{background:#5BA461}}
.ectx p{{font-size:48px;line-height:1.3;font-weight:600}}.ectx p+p{{font-size:42px;font-weight:500;color:#3C493F;margin-top:40px}}
.ectx .ico{{width:120px;height:120px;border-radius:50%;background:#E6EFE4;color:#276B48;display:flex;align-items:center;justify-content:center;margin-top:auto;margin-bottom:48px}}
/* pra salvar */
.ps{{background:#E6EFE4}}
.cola{{background:#F7F7F2;border-radius:28px;box-shadow:0 20px 50px rgba(8,47,41,.14);padding:64px 56px;margin-top:auto;margin-bottom:auto;position:relative}}
.cola .fita{{position:absolute;right:56px;top:-14px;width:96px;height:150px;background:#082F29;clip-path:polygon(0 0,100% 0,100% 100%,50% 78%,0 100%);display:flex;justify-content:center;padding-top:34px;color:#9FD3A6}}
.cola .chipc{{display:inline-block;font-size:26px;font-weight:800;letter-spacing:.16em;text-transform:uppercase;color:#F7F7F2;padding:14px 26px;border-radius:40px}}
.cola h3{{font-size:30px;font-weight:700;color:#3C493F;margin:26px 0 36px;letter-spacing:.04em}}
.q{{display:flex;gap:26px;align-items:flex-start;padding:26px 0;border-top:2px dashed #D3DCD0}}
.q i{{flex:none;width:44px;height:44px;border:4px solid #276B48;border-radius:10px;margin-top:4px}}
.q span{{font-size:40px;line-height:1.3;font-weight:600;color:#082F29}}
.ps .foot{{color:#3C493F}}
/* notícia */
.nw{{background:#F3EFE6;color:#1D1D1B}}
.mast{{position:absolute;left:96px;right:96px;top:56px;display:flex;justify-content:space-between;font-size:22px;font-weight:800;letter-spacing:.16em;text-transform:uppercase;border-bottom:3px double #1D1D1B;padding-bottom:16px}}
.nw h1{{font-family:L;font-weight:700;font-size:100px;line-height:1.02;margin-top:auto}}
.nw h1 em{{font-style:italic;color:#276B48}}
.nw .sub{{font-family:L;font-style:italic;font-size:38px;color:#4A4A44;margin-top:36px;margin-bottom:90px;border-top:2px solid #1D1D1B;padding-top:24px}}
.papel{{background:#FBF8F1;padding:60px 56px 70px;box-shadow:0 18px 40px rgba(0,0,0,.12);transform:rotate(-1.4deg);clip-path:polygon(0 2%,6% 0,14% 1.5%,22% 0,31% 1.8%,40% .4%,52% 1.6%,63% 0,74% 1.4%,85% .2%,94% 1.6%,100% 0,100% 98%,93% 100%,84% 98.4%,73% 100%,62% 98.2%,50% 99.8%,39% 98.3%,28% 100%,17% 98.5%,8% 100%,0 98.6%);margin-top:auto;margin-bottom:auto}}
.papel .cab{{display:flex;justify-content:space-between;font-size:22px;font-weight:800;letter-spacing:.14em;text-transform:uppercase;border-bottom:2px solid #1D1D1B;padding-bottom:14px}}
.papel h2{{font-family:L;font-size:66px;line-height:1.08;font-weight:700;margin:30px 0}}
.papel .meta{{font-size:24px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#276B48}}
.papel .obs{{font-size:20px;color:#6A6A62;margin-top:8px}}
.col{{margin-top:auto;margin-bottom:auto;border-left:6px solid #276B48;padding-left:44px}}
.col .kick{{font-size:24px;font-weight:800;letter-spacing:.18em;text-transform:uppercase;color:#276B48;margin-bottom:30px}}
.col p{{font-family:L;font-size:50px;line-height:1.3}}
.col p:first-of-type::first-letter{{float:left;font-size:150px;line-height:.85;padding:8px 18px 0 0;font-weight:700;color:#276B48}}
.col p+p{{font-size:44px;margin-top:36px;color:#3C3C36}}
.col p b{{color:#276B48}}
.nw .foot{{color:#4A4A44}}
/* isso contra aquilo */
.sp{{padding:0}}
.sp .m{{height:50%;padding:96px 96px 0;position:relative}}
.sp .v{{background:#E6E8E2;color:#3C493F}}.sp .n{{background:#082F29;color:#F7F7F2}}
.sp .lab{{display:flex;align-items:center;gap:22px;font-size:30px;font-weight:800;letter-spacing:.16em;text-transform:uppercase}}
.sp .icn{{width:70px;height:70px;border-radius:50%;display:flex;align-items:center;justify-content:center}}
.sp .v .icn{{background:#B9BFB6;color:#F7F7F2}}.sp .n .icn{{background:#5BA461;color:#082F29}}
.sp p{{font-size:44px;line-height:1.3;font-weight:600;margin-top:34px}}
.sp .v p{{font-weight:500}}.sp .n p b{{color:#9FD3A6}}
.sp .sit{{position:absolute;left:96px;right:96px;bottom:40px;font-size:24px;font-weight:800;letter-spacing:.16em;text-transform:uppercase;color:#276B48}}
.sp .foot{{color:#9FD3A6}}
.spc h1{{font-size:84px;line-height:1.05;font-weight:800;position:absolute;left:96px;right:96px}}
.spc .v h1{{bottom:60px;color:#8A948C}}.spc .n h1{{top:60px;color:#F7F7F2}}.spc .n h1 em{{font-style:normal;color:#5BA461}}
.vs{{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:120px;height:120px;border-radius:50%;background:#5BA461;color:#082F29;display:flex;align-items:center;justify-content:center;font-size:40px;font-weight:800;z-index:3}}
"""


def foot(i, n):
    return f'<div class="foot"><span>{RODAPE}</span><span>{i}/{n}</span></div>'


def bar(i, n):
    return f'<div class="bar" style="width:{round(1080*i/n)}px"></div>'


def fecho(s, i, n):
    return render.slide(s, i, n, RODAPE)


def capa_padrao(s, i, n):
    return render.slide(s, i, n, RODAPE)


# ---------- 1 · passo a passo ----------
def passo(spec):
    sl = spec["slides"]; n = len(sl); out = []
    icons = ["caderno", "raio", "ampulheta", "escudo"]
    def trk(k):
        h = ""
        for j in range(1, 5):
            h += f'<i class="{"on" if j <= k else ""}">{j}</i>'
            if j < 4: h += f'<b class="{"on" if j < k else ""}"></b>'
        return f'<div class="trk">{h}</div>'
    for i, s in enumerate(sl, 1):
        t = s["tipo"]
        if t == "capa":
            stack = "".join(f'<div style="display:flex;align-items:center;gap:20px;margin-left:{k*70}px;opacity:{0.45+k*0.18}"><span style="width:64px;height:64px;border-radius:50%;background:#5BA461;color:#082F29;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:30px">{k+1}</span>{ic(icons[k],52,"#9FD3A6")}</div>' for k in range(4))
            out.append(f'<div class="s dark capa"><div class="eb">Passo a passo</div><div style="display:flex;flex-direction:column;gap:22px;margin-top:80px">{stack}</div><h1>{fmt(s["titulo"])}</h1><div class="swipe">Deslize para ler</div>{foot(i,n)}</div>')
        elif t == "item":
            k = int(s["num"])
            out.append(f'<div class="s light pt">{bar(i,n)}{trk(k)}<div class="pcirc">{ic(icons[k-1],120,"#9FD3A6",1.6)}</div>'
                       f'<div class="ptag">Passo {k} de 4</div><h2>{fmt(s["titulo"])}</h2>{ps(s["paragrafos"])}<div style="margin-top:auto"></div>{foot(i,n)}</div>')
        elif t == "texto" and i == 2:
            out.append(f'<div class="s light pt">{bar(i,n)}<div class="risco"><small>O jeito de sempre</small><s>“Da próxima vez vai ser diferente.”</s></div>'
                       f'<div style="margin-top:60px">{ps(s["paragrafos"])}</div><div style="margin-top:auto"></div>{foot(i,n)}</div>')
        elif t == "texto":
            out.append(f'<div class="s light pt">{bar(i,n)}{trk(4)}<div class="ptag" style="margin-top:auto">Depois dos 4 passos</div><div style="margin-top:30px">{ps(s["paragrafos"])}</div><div style="margin-top:auto"></div>{foot(i,n)}</div>')
        else:
            out.append(fecho(s, i, n))
    return out


# ---------- 2 · lista ----------
def lista(spec):
    sl = spec["slides"]; n = len(sl); out = []
    icons = ["loop", "raio", "bateria", "estrela", "volta"]
    tot = sum(1 for s in sl if s["tipo"] == "item")
    for i, s in enumerate(sl, 1):
        if s["tipo"] == "item":
            k = int(s["num"])
            dots = "".join(f'<i class="{"on" if j == k else ""}"></i>' for j in range(1, tot + 1))
            out.append(f'<div class="s ls">{bar(i,n)}<div class="big">{k}</div><div class="ico">{ic(icons[k-1],86,"#082F29",1.7)}</div>'
                       f'<h2>{fmt(s["titulo"])}</h2>{ps(s["paragrafos"])}<div class="dots">{dots}</div>{foot(i,n)}</div>')
        elif s["tipo"] == "capa":
            grid = "".join(f'<span style="width:120px;height:120px;border-radius:26px;background:{"#5BA461" if j==0 else "rgba(159,211,166,.18)"};display:flex;align-items:center;justify-content:center;color:{"#082F29" if j==0 else "#9FD3A6"}">{ic(icons[j],62,"currentColor")}</span>' for j in range(5))
            out.append(f'<div class="s dark capa"><div class="eb">Lista</div><div style="display:flex;gap:18px;margin-top:90px">{grid}</div><h1>{fmt(s["titulo"])}</h1><div class="swipe">Deslize para ler</div>{foot(i,n)}</div>')
        else:
            out.append(fecho(s, i, n))
    return out


# ---------- 3 · storytelling ----------
def story(spec):
    sl = spec["slides"]; n = len(sl); out = []
    caps = {2: "Capítulo 1 · O começo", 3: "Capítulo 2 · A tensão", 4: "Capítulo 3 · A virada", 5: "Capítulo 4 · Hoje", 6: "A lição"}
    def par(p):
        if p.startswith("[CONFERIR]") or p.startswith("[FALTA FATO]"):
            return f'<p class="conf">{fmt(p)}</p>'
        return f"<p>{fmt(p)}</p>"
    for i, s in enumerate(sl, 1):
        t = s["tipo"]
        if t == "capa":
            out.append(f'<div class="s stc"><div class="aspas">“</div><h1>{fmt(s["titulo"])}</h1><div class="who">Edson Costa · a história da P3C</div>{foot(i,n)}</div>')
        elif t == "texto":
            top = 140 + (i - 2) * 150
            out.append(f'<div class="s st">{bar(i,n)}<div class="linha"></div><div class="marco" style="top:{top}px"></div>'
                       f'<div class="cap">{caps.get(i,"")}</div>{"".join(par(p) for p in s["paragrafos"])}<div style="margin-top:auto"></div>{foot(i,n)}</div>')
        else:
            out.append(fecho(s, i, n))
    return out


# ---------- 4 · opinião forte ----------
def opiniao(spec):
    sl = spec["slides"]; n = len(sl); out = []
    for i, s in enumerate(sl, 1):
        t = s["tipo"]
        if t == "capa":
            out.append(f'<div class="s op"><div class="lb">Opinião forte</div><div class="selo">P3C<br>discorda</div><h1>{fmt(s["titulo"])}</h1><div class="swipe" style="color:#082F29">Deslize para ler</div>{foot(i,n)}</div>')
        elif t == "texto" and i == 3:
            a, b = s["paragrafos"]
            out.append(f'<div class="s op">{bar(i,n)}<div class="duo"><div class="a">{ic("x",70,"#082F29",2.4)}<h4>O conselho comum</h4><p>{fmt(a)}</p></div>'
                       f'<div class="b">{ic("lupa",70,"#9FD3A6",2.2)}<h4 style="color:#9FD3A6">A P3C pergunta</h4><p>{fmt(b.replace("A P3C pergunta ","").capitalize())}</p></div></div>{foot(i,n)}</div>')
        elif t == "texto" and len(s["paragrafos"]) == 1:
            out.append(f'<div class="s op">{bar(i,n)}<div class="metaf">{ic("torneira",260,"#082F29",1.5)}</div><div class="t1" style="margin-top:50px">{fmt(s["paragrafos"][0])}</div><div style="margin-top:auto"></div>{foot(i,n)}</div>')
        elif t == "texto":
            p = s["paragrafos"]
            out.append(f'<div class="s op">{bar(i,n)}<div class="t1">{fmt(p[0])}</div>{"".join(f"<div class=t2>{fmt(x)}</div>" for x in p[1:])}<div style="margin-top:auto"></div>{foot(i,n)}</div>')
        else:
            out.append(fecho(s, i, n))
    return out


# ---------- 5 · estudo de caso ----------
def estudo(spec):
    sl = spec["slides"]; n = len(sl); out = []
    for i, s in enumerate(sl, 1):
        t = s["tipo"]
        if t == "capa":
            cells = "".join(f'<i class="{"on" if j < 36 else ("half" if j == 36 else "")}"></i>' for j in range(100))
            out.append(f'<div class="s dark capa"><div class="eb">Estudo de caso · pesquisa</div><div class="waffle" style="width:420px;margin-top:70px;opacity:.9">{cells.replace("#DDE6DA","")}</div><h1 style="font-size:84px">{fmt(s["titulo"])}</h1><div class="swipe">Deslize para ler</div>{foot(i,n)}</div>'
                       .replace('class="waffle"', 'class="waffle wd"'))
        elif t == "dado":
            cells = "".join(f'<i class="{"on" if j < 36 else ("half" if j == 36 else "")}"></i>' for j in range(100))
            out.append(f'<div class="s ec">{bar(i,n)}<div class="lb">O número</div><div class="ecrow" style="margin-top:auto"><div class="waffle" style="margin-top:0">{cells}</div><div class="ecbig">{html.escape(s["numero"])}</div></div>'
                       f'<div class="ecleg">{fmt(s["legenda"])}</div><div class="ecsrc">Fonte: {html.escape(s["fonte"])}</div><div style="margin-top:auto"></div>{foot(i,n)}</div>')
        elif t == "texto" and i == 3:
            out.append(f'<div class="s ec">{bar(i,n)}<div class="lb">Quem foi ouvido</div><div class="ficha">'
                       f'<div>{ic("pessoas",70)}<span>4.601 pessoas<small>com mais de 16 anos</small></span></div>'
                       f'<div>{ic("calendario",70)}<span>Abril a junho de 2026<small>período da coleta</small></span></div>'
                       f'<div>{ic("globo",70)}<span>Pesquisa on-line<small>o índice não serve de diagnóstico individual</small></span></div>'
                       f'</div><div class="ecsrc">Fonte: Instituto Cactus e AtlasIntel, Panorama da Saúde Mental 2026</div><div style="margin-top:auto"></div>{foot(i,n)}</div>')
        elif t == "texto" and i == 5:
            out.append(f'<div class="s ec">{bar(i,n)}<div class="lb">O contraste</div><div class="barras">'
                       f'<div class="ecleg" style="margin:0 0 10px">Índice de saúde mental do estudo, de 0 a 1.000</div>'
                       f'<div class="barra"><div class="rot"><span>Sem solidão</span><span>782</span></div><div class="trilho"><div class="ench" style="width:78.2%"></div></div></div>'
                       f'<div class="barra b2"><div class="rot"><span>Solidão mais frequente</span><span>383</span></div><div class="trilho"><div class="ench" style="width:38.3%"></div></div></div>'
                       f'</div><div class="ecsrc">Fonte: Instituto Cactus e AtlasIntel, Panorama da Saúde Mental 2026</div><div style="margin-top:auto"></div>{foot(i,n)}</div>')
        elif t == "texto":
            icn = "olho" if i == 4 else "elo"
            out.append(f'<div class="s ec ectx">{bar(i,n)}<div class="lb">{"A leitura P3C" if i == 4 else "Para observar em você"}</div><div class="ico">{ic(icn,66)}</div>{ps(s["paragrafos"])}<div style="margin-top:auto"></div>{foot(i,n)}</div>')
        else:
            out.append(fecho(s, i, n))
    return out


# ---------- 6 · pra salvar ----------
def salvar(spec):
    sl = spec["slides"]; n = len(sl); out = []
    cores = {"01": ("#5BA461", "casa"), "02": ("#276B48", "espelho"), "03": ("#082F29", "onda"), "04": ("#8A7A3A", "folha")}
    for i, s in enumerate(sl, 1):
        t = s["tipo"]
        if t == "capa":
            out.append(f'<div class="s dark capa"><div class="eb">Pra salvar</div><div style="position:absolute;right:96px;top:110px;color:#9FD3A6">{ic("marcador",150,"#9FD3A6",1.4)}</div><h1>{fmt(s["titulo"])}</h1><div class="swipe">Salve e volte quando quiser</div>{foot(i,n)}</div>')
        elif t == "item":
            cor, icn = cores.get(s["num"], ("#276B48", "check"))
            qs = "".join(f'<div class="q"><i></i><span>{fmt(p)}</span></div>' for p in s["paragrafos"])
            out.append(f'<div class="s ps">{bar(i,n)}<div class="cola"><div class="fita">{ic("marcador",34,"#9FD3A6")}</div>'
                       f'<span class="chipc" style="background:{cor}">{ic(icn,30,"#F7F7F2",2)} &nbsp;{html.escape(s["titulo"])}</span>'
                       f'<h3>Cola P3C · parte {int(s["num"])} de 4</h3>{qs}</div>{foot(i,n)}</div>')
        elif t == "texto":
            out.append(f'<div class="s ps">{bar(i,n)}<div class="cola"><span class="chipc" style="background:#8A7A3A">{ic("folha",30,"#F7F7F2",2)} &nbsp;Como usar</span>'
                       f'<div style="margin-top:40px" class="ectx">{ps(s["paragrafos"])}</div></div>{foot(i,n)}</div>')
        else:
            out.append(fecho(s, i, n))
    return out


# ---------- 7 · notícia ----------
def noticia(spec):
    sl = spec["slides"]; n = len(sl); out = []
    mast = '<div class="mast"><span>Edição P3C</span><span>30 nov 2026</span></div>'
    kick = {3: "Por que importa", 4: "O padrão por trás", 5: "No seu dia a dia"}
    for i, s in enumerate(sl, 1):
        t = s["tipo"]
        if t == "capa":
            out.append(f'<div class="s nw">{mast}<h1>{fmt(s["titulo"])}</h1><div class="sub">O fato da semana, lido pela P3C</div>{foot(i,n)}</div>')
        elif t == "recorte":
            out.append(f'<div class="s nw">{mast}<div class="papel"><div class="cab"><span>Aconteceu</span><span>{html.escape(s["data"])}</span></div>'
                       f'<h2>{fmt(s["manchete"])}</h2><div class="meta">{html.escape(s["veiculo"])} · {html.escape(s["data"])}</div><div class="obs">Resumo da P3C a partir da matéria. Link na legenda.</div></div>{foot(i,n)}</div>')
        elif t == "texto":
            out.append(f'<div class="s nw">{mast}<div class="col"><div class="kick">{kick.get(i,"")}</div>{ps(s["paragrafos"])}</div>{foot(i,n)}</div>')
        else:
            out.append(fecho(s, i, n))
    return out


# ---------- 9 · isso contra aquilo ----------
def contra(spec):
    sl = spec["slides"]; n = len(sl); out = []
    for i, s in enumerate(sl, 1):
        t = s["tipo"]
        if t == "capa":
            a, b = s["titulo"].split(" ou ")
            out.append(f'<div class="s sp spc"><div class="m v"><div class="lab">{ic("x",40,"#8A948C",2.6)} Isso</div><h1>{fmt(a)}</h1></div>'
                       f'<div class="vs">ou</div><div class="m n"><h1>{fmt(b[0].upper()+b[1:])}</h1><div class="lab" style="position:absolute;bottom:130px;color:#9FD3A6">{ic("check",40,"#5BA461",2.6)} Aquilo</div>{foot(i,n)}</div></div>')
        elif t == "item":
            v, nv = s["paragrafos"]
            v = v.replace("Aliviar: ", ""); nv = nv.replace("**Entender:** ", "")
            out.append(f'<div class="s sp">{bar(i,n)}<div class="m v"><div class="lab"><span class="icn">{ic("x",36,"#F7F7F2",2.6)}</span>Aliviar</div><p>{fmt(v[0].upper()+v[1:])}</p>'
                       f'<div class="sit">{html.escape(s["num"])} · {html.escape(s["titulo"])}</div></div>'
                       f'<div class="m n"><div class="lab"><span class="icn">{ic("check",36,"#082F29",2.6)}</span>Entender</div><p>{fmt(nv[0].upper()+nv[1:])}</p>{foot(i,n)}</div></div>')
        elif t == "texto":
            out.append(render.slide(s, i, n, RODAPE))
        else:
            out.append(fecho(s, i, n))
    return out


ESTILOS = [
    ("01-passo-a-passo", "D-passo-a-passo", passo),
    ("02-lista", "A-lista-sinais-de-padrao", lista),
    ("03-storytelling", "E-storytelling", story),
    ("04-opiniao-forte", "F-opiniao-forte", opiniao),
    ("05-estudo-de-caso", "G-estudo-de-caso", estudo),
    ("06-pra-salvar", "C-pra-salvar-perguntas", salvar),
    ("07-noticia", "H-noticia", noticia),
    ("09-isso-contra-aquilo", "B-isso-contra-aquilo", contra),
]

EXTRA_DARK = ".wd i{background:rgba(159,211,166,.18)}.wd i.on{background:#5BA461}.wd i.half{background:linear-gradient(90deg,#5BA461 50%,rgba(159,211,166,.18) 50%)}"


def main(sel=None):
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        for nome, caso, fn in ESTILOS:
            if sel and sel not in nome:
                continue
            spec = json.loads((CASOS / caso / "spec.json").read_text(encoding="utf-8"))
            od = OUT / nome; od.mkdir(parents=True, exist_ok=True)
            for f in od.glob("*.png"): f.unlink()
            for i, h in enumerate(fn(spec), 1):
                tmp = MODELO / f"_v2_{i}.html"
                tmp.write_text(f'<!doctype html><meta charset="utf-8"><style>{CSS}{EXTRA_DARK}</style>{h}', encoding="utf-8")
                pg.goto(tmp.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
                if pg.evaluate("[...document.querySelectorAll('.s')].some(e=>e.scrollHeight>e.clientHeight+2)"):
                    print(f"AVISO {nome} slide {i}: transborda")
                pg.screenshot(path=str(od / f"{i:02d}.png")); tmp.unlink()
            print(nome, "ok")
        b.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
