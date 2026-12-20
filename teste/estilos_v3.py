#!/usr/bin/env python3
"""PROPOSTA v3: 9 estilos, 9 linguagens visuais (temas novos em teste/casos3).
Não altera o modelo oficial. Uso: python3 teste/estilos_v3.py [filtro]
"""
import html, json, pathlib, sys
T = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(T))
import estilos_v2 as v2  # noqa: E402
from estilos_v2 import ic, foot, bar, fmt, ps, render, MODELO  # noqa: E402
from playwright.sync_api import sync_playwright

import os
CASOS = T / os.environ.get("CASOS", "casos3")
OUT = T / "v3"
LORA = "font-family:L"

CSS = v2.CSS + v2.EXTRA_DARK + """
.s{isolation:isolate}
.gw{position:absolute;font-family:L;font-style:italic;font-weight:600;line-height:.8;white-space:nowrap;pointer-events:none;z-index:-1}
.lora{font-family:L}
/* 1 passo a passo · manual */
.bp{background:#F7F7F2;background-image:linear-gradient(#E6ECE3 2px,transparent 2px),linear-gradient(90deg,#E6ECE3 2px,transparent 2px);background-size:54px 54px}
.bp .num{position:absolute;z-index:-1;right:70px;top:120px;font-family:L;font-style:italic;font-size:330px;line-height:.8;color:#5BA461;opacity:.9}
.bp .ptag{margin-top:0}
.trilha{position:absolute;left:0;right:0;bottom:150px;height:60px}
.bpc{background:#082F29;color:#F7F7F2}
.bpc h1{font-family:L;font-weight:600;font-size:92px;line-height:1.05;margin-top:auto}
.bpc h1 em{font-style:italic;color:#9FD3A6}
/* 2 lista · editorial escuro com ouro */
.ed{background:#0B1F1A;color:#F3EEE3}
.ed .big{z-index:-1;right:50px;top:60px;font-family:L;font-style:italic;font-size:560px;line-height:.8;color:transparent;-webkit-text-stroke:3px rgba(201,169,110,.55);margin:0}
.ed .ico{width:130px;height:130px;border-radius:50%;border:3px solid #C9A96E;color:#C9A96E;display:flex;align-items:center;justify-content:center;margin-top:auto}
.ed .kick{font-size:24px;font-weight:800;letter-spacing:.24em;color:#C9A96E;text-transform:uppercase;margin-top:50px}
.ed h2{font-family:L;font-weight:600;font-size:76px;line-height:1.05;margin:22px 0 30px}
.ed hr{border:0;height:2px;background:linear-gradient(90deg,#C9A96E,transparent);width:60%;margin:0 0 34px}
.ed p{font-size:40px;line-height:1.4;font-weight:500;color:#CFC8B8}.ed p b{color:#E6C98F}
.ed .dots i{background:rgba(201,169,110,.3)}.ed .dots i.on{background:#C9A96E}
.ed .foot{color:#C9A96E;opacity:.8}
.edc{background:#0B1F1A;color:#F3EEE3}
.edc h1{font-family:L;font-weight:600;font-size:100px;line-height:1.02;margin-top:auto}
.edc h1 em{font-style:italic;color:#C9A96E}
.edc .eb{color:#C9A96E}
/* 3 storytelling · diário */
.st{background:#EFE9DC;background-image:radial-gradient(rgba(120,100,60,.06) 1px,transparent 1px);background-size:6px 6px}
.polar{position:absolute;right:90px;top:150px;width:520px;background:#fff;padding:22px 22px 80px;box-shadow:0 18px 40px rgba(0,0,0,.18);transform:rotate(4deg)}

.polar span{position:absolute;bottom:22px;left:0;right:0;text-align:center;font-family:L;font-style:italic;font-size:32px;color:#4A4636}
.fita2{position:absolute;width:180px;height:50px;background:rgba(201,169,110,.55);top:-22px;left:170px;transform:rotate(-6deg)}
.stc2{background:#2A2A24;color:#EFE9DC}
.stc2 h1{font-family:L;font-style:italic;font-weight:500;font-size:92px;line-height:1.06;margin-top:auto;max-width:900px}
.stc2 h1 em{color:#9FD3A6}
.stc2 .who{margin-top:40px;margin-bottom:90px;font-size:26px;font-weight:700;letter-spacing:.18em;text-transform:uppercase;color:#9FD3A6}
.stc2 .foot{color:#C9BFA8}
/* 4 opinião forte · manifesto */
.op .gw{color:rgba(8,47,41,.12);font-family:M;font-style:normal;font-weight:800;font-size:330px;left:-30px;top:420px;letter-spacing:-.04em}
.op b{background:linear-gradient(transparent 58%,#F7F7F2 58%,#F7F7F2 90%,transparent 90%);color:#082F29!important;padding:0 6px}
/* 5 estudo de caso · relatório */
.ec .phone{position:absolute;right:96px;top:150px;color:#276B48}
/* 6 pra salvar · cola */
/* 7 notícia · jornal */
.nw{background-image:radial-gradient(rgba(0,0,0,.035) 1px,transparent 1px);background-size:5px 5px}
/* 8 vitrine · produto */
.vt{background:radial-gradient(ellipse at 50% 38%,#1F5A47 0%,#082F29 55%,#041A16 100%);color:#F3EEE3;align-items:center;text-align:center}
.vt .foot{color:#9FD3A6;left:96px;right:96px}
.book{position:relative;width:420px;height:600px;margin:110px auto 0;transform:perspective(1600px) rotateY(-18deg);transform-style:preserve-3d;box-shadow:40px 50px 80px rgba(0,0,0,.55)}
.book.lado{transform:perspective(1600px) rotateY(28deg) rotateZ(-4deg)}
.book .cv{position:absolute;inset:0;background:linear-gradient(150deg,#0E3F36,#082F29 60%,#05211C);border-radius:4px 10px 10px 4px;padding:56px 44px;display:flex;flex-direction:column;text-align:left;border-left:10px solid #041A16}
.book .cv small{font-size:18px;letter-spacing:.24em;color:#C9A96E;font-weight:800;text-transform:uppercase}
.book .cv h3{font-family:L;font-size:64px;line-height:1.02;font-weight:600;color:#F3EEE3;margin-top:auto}
.book .cv h3 em{font-style:italic;color:#C9A96E;display:block;font-size:44px;margin-top:10px}
.book .cv .au{margin-top:40px;font-size:22px;letter-spacing:.16em;text-transform:uppercase;color:#9FD3A6;font-weight:700}
.book .pg{position:absolute;top:8px;bottom:8px;right:-18px;width:18px;background:repeating-linear-gradient(90deg,#efe9dc 0 2px,#d8d0bd 2px 3px);transform:rotateY(90deg);transform-origin:left}
.vt h1{font-family:L;font-weight:600;font-size:100px;line-height:1;margin-top:auto}
.vt h1 em{font-style:italic;color:#C9A96E}
.vt .cap{font-size:34px;font-weight:700;letter-spacing:.06em;margin-top:auto;margin-bottom:110px;color:#F3EEE3}
.vt .nota{font-size:20px;color:#9FD3A6;opacity:.7;margin-top:14px}
.vt .q{all:unset;font-family:L;font-style:italic;font-size:58px;line-height:1.3;margin:auto 0;color:#F3EEE3}
.vt .aspas{font-family:L;font-size:260px;line-height:.6;color:#C9A96E;margin-top:160px}
.vt .lin{font-size:40px;font-weight:600;border:2px solid rgba(201,169,110,.6);border-radius:16px;padding:28px 36px;margin-top:24px;width:100%}
.vt .eb{color:#C9A96E}
.vt b{color:#C9A96E}
.vt p em{color:#C9A96E}
/* 9 isso contra aquilo · diagonal */
.sp:not(.spc) .m.v{clip-path:polygon(0 0,100% 0,100% 88%,0 100%)}
.sp:not(.spc) .m.n{margin-top:-80px;padding-top:150px;height:calc(50% + 80px)}
/* fechos por estilo */
.f-bp{background:#F7F7F2;background-image:linear-gradient(#E6ECE3 2px,transparent 2px),linear-gradient(90deg,#E6ECE3 2px,transparent 2px);background-size:54px 54px}
.f-ed{background:#F3EEE3}.f-ed h1{font-family:L;font-weight:600;font-size:84px}.f-ed h1 em{font-style:italic;color:#A8843F}.f-ed .eb{color:#A8843F}
.f-st{background:#EFE9DC}.f-st h1{font-family:L;font-style:italic;font-weight:500;font-size:84px;color:#2A2A24}.f-st h1 em{color:#276B48}
.f-op{background:#5BA461}.f-op h1{text-transform:uppercase;font-size:82px;line-height:1;color:#082F29}.f-op h1 em{color:#F7F7F2}.f-op .eb{color:#082F29}.f-op .foot{color:#082F29}
.f-ps{background:#E6EFE4}
.f-nw{background:#F3EFE6}.f-nw h1{font-family:L;font-weight:700;font-size:84px;color:#1D1D1B}.f-nw h1 em{font-style:italic;color:#276B48}.f-nw .eb{color:#276B48}
.f-vt{background:#F3EEE3}.f-vt h1{font-family:L;font-weight:600;font-size:84px}.f-vt h1 em{font-style:italic;color:#A8843F}
.f-sp{background:linear-gradient(180deg,#E6E8E2 50%,#F7F7F2 50%)}
/* correções */
.polar>.ph{height:520px;background:linear-gradient(160deg,#cfc6b0,#8f9a8c);display:flex;align-items:center;justify-content:center;text-align:center;font-size:28px;font-weight:700;color:#fff;letter-spacing:.06em;padding:40px}
.op .duo .b b{background:none;color:#9FD3A6!important;padding:0}
.op .duo p{font-size:38px}
.op .gw{top:auto;bottom:120px;color:rgba(8,47,41,.09)}
"""


def gw(txt, css):
    return f'<div class="gw" style="{css}">{html.escape(txt)}</div>'


def trilha(i, n):
    # linha pontilhada que atravessa os slides (efeito panorama)
    y0 = 30 + (i % 2) * 20
    return (f'<svg class="trilha" viewBox="0 0 1080 60" preserveAspectRatio="none"><path d="M0 {y0} C 360 {60-y0}, 720 {y0}, 1080 {60-y0}" '
            f'stroke="#5BA461" stroke-width="4" stroke-dasharray="14 14" fill="none"/></svg>')


FCLS = {"passo": "f-bp", "lista": "f-ed", "story": "f-st", "opiniao": "f-op", "estudo": "f-ec", "salvar": "f-ps",
        "noticia": "f-nw", "vitrine": "f-vt", "contra": "f-sp"}


def fecho(s, i, n):
    import inspect
    nome = inspect.stack()[1].function
    return render.slide(s, i, n, v2.RODAPE).replace('class="s light fecho"', f'class="s light fecho {FCLS.get(nome, "")}"', 1)


# 1 · passo a passo
def passo(spec):
    sl = spec["slides"]; n = len(sl); out = []
    icons = ["ampulheta", "lupa", "elo", "balao"]
    def trk(k):
        h = ""
        for j in range(1, 5):
            h += f'<i class="{"on" if j <= k else ""}">{j}</i>'
            if j < 4: h += f'<b class="{"on" if j < k else ""}"></b>'
        return f'<div class="trk" style="width:520px">{h}</div>'
    for i, s in enumerate(sl, 1):
        t = s["tipo"]
        if t == "capa":
            out.append(f'<div class="s bpc">{gw(spec.get("fantasma","calma"),"right:-40px;top:120px;font-size:330px;color:rgba(159,211,166,.10)")}<div class="eb">Passo a passo · 4 passos</div>'
                       f'<h1>{fmt(s["titulo"])}</h1><div class="swipe">Deslize para ler</div>{foot(i,n)}</div>')
        elif t == "item":
            k = int(s["num"])
            out.append(f'<div class="s bp pt">{bar(i,n)}<div class="num">0{k}</div>{trk(k)}<div class="pcirc" style="width:170px;height:170px;margin-top:auto">{ic(icons[k-1],90,"#9FD3A6",1.6)}</div>'
                       f'<div class="ptag" style="margin-top:44px">Passo {k} de 4</div><h2>{fmt(s["titulo"])}</h2>{ps(s["paragrafos"])}<div style="height:170px"></div>{trilha(i,n)}{foot(i,n)}</div>')
        elif t == "texto" and i == 2:
            out.append(f'<div class="s bp pt">{bar(i,n)}<div class="risco"><small>A reação de sempre</small><s>{html.escape(spec.get("risco","“Mas eu só fiz o que pediram!”"))}</s></div>'
                       f'<div style="margin-top:60px">{ps(s["paragrafos"])}</div><div style="height:170px"></div>{trilha(i,n)}{foot(i,n)}</div>')
        elif t == "texto":
            out.append(f'<div class="s bp pt">{bar(i,n)}{trk(4)}<div class="ptag" style="margin-top:auto">Depois dos 4 passos</div><div style="margin-top:30px">{ps(s["paragrafos"])}</div><div style="height:170px"></div>{trilha(i,n)}{foot(i,n)}</div>')
        else:
            out.append(fecho(s, i, n))
    return out


# 2 · lista
def lista(spec):
    sl = spec["slides"]; n = len(sl); out = []
    icons = ["balao", "estrela", "olho", "bateria", "seta"]
    tot = sum(1 for s in sl if s["tipo"] == "item")
    for i, s in enumerate(sl, 1):
        t = s["tipo"]
        if t == "capa":
            out.append(f'<div class="s edc">{gw("5","right:40px;top:40px;font-size:900px;color:transparent;-webkit-text-stroke:3px rgba(201,169,110,.35)")}<div class="eb">Lista · 5 sinais</div>'
                       f'<h1>{fmt(s["titulo"])}</h1><div class="swipe" style="color:#C9A96E">Deslize para ler</div>{foot(i,n)}</div>')
        elif t == "item":
            k = int(s["num"])
            dots = "".join(f'<i class="{"on" if j == k else ""}"></i>' for j in range(1, tot + 1))
            out.append(f'<div class="s ed">{bar(i,n)}<div class="big">{k}</div><div class="ico">{ic(icons[k-1],66,"#C9A96E",1.6)}</div>'
                       f'<div class="kick">Sinal {k} de {tot}</div><h2>{fmt(s["titulo"])}</h2><hr>{ps(s["paragrafos"])}<div class="dots">{dots}</div>{foot(i,n)}</div>')
        else:
            out.append(fecho(s, i, n))
    return out


# 3 · storytelling
def story(spec):
    sl = spec["slides"]; n = len(sl); out = []
    caps = {2: "Capítulo 1 · A pergunta", 3: "Capítulo 2 · O limite do rótulo", 4: "Capítulo 3 · A escolha", 5: "Capítulo 4 · O método", 6: "A lição"}
    caps.update({int(k): v for k, v in spec.get("capitulos", {}).items()})
    who = spec.get("assinatura", "Uma história do consultório · por Edson Costa")
    if spec.get("sem_foto"):
        # sem foto do Edson: só elementos gráficos da marca (três camadas)
        camadas = "".join(
            f'<path d="M260 {y} L420 {y+80} L260 {y+160} L100 {y+80} Z" fill="{c}"/>'
            for y, c in ((250, "#082F29"), (180, "#276B48"), (110, "#5BA461")))
        foto = (f'<div class="ph" style="height:400px;background:linear-gradient(160deg,#EFE9DC,#D9E6D5)"><svg viewBox="0 0 520 520" width="360" height="360">'
                f'{camadas}</svg></div><span>{html.escape(spec.get("legenda_polar", "Origem · Formato · Excesso"))}</span>')
    else:
        foto = '<div class="ph">[CONFERIR] FOTO SUA<br>no consultório, luz natural</div><span>Edson Costa</span>'
    def par(p):
        if p.startswith("[CONFERIR]") or p.startswith("[FALTA FATO]"):
            return f'<p class="conf">{fmt(p)}</p>'
        return f"<p>{fmt(p)}</p>"
    for i, s in enumerate(sl, 1):
        t = s["tipo"]
        if t == "capa":
            out.append(f'<div class="s stc2"><div class="polar"{' style="top:110px;width:440px"' if spec.get("sem_foto") else ""}><div class="fita2"></div>{foto}</div>'
                       f'<h1>{fmt(s["titulo"])}</h1><div class="who">{html.escape(who)}</div>{foot(i,n)}</div>')
        elif t == "texto":
            top = 140 + (i - 2) * 150
            out.append(f'<div class="s st">{bar(i,n)}<div class="linha"></div><div class="marco" style="top:{top}px"></div>'
                       f'<div class="cap">{caps.get(i,"")}</div>{"".join(par(p) for p in s["paragrafos"])}<div style="margin-top:auto"></div>{foot(i,n)}</div>')
        else:
            out.append(fecho(s, i, n))
    return out


# 4 · opinião forte
def opiniao(spec):
    sl = spec["slides"]; n = len(sl); out = []
    for i, s in enumerate(sl, 1):
        t = s["tipo"]
        g = gw(spec.get("palavra_fundo", "RÓTULO"), "")
        if t == "capa":
            out.append(f'<div class="s op">{g}<div class="lb">Opinião forte</div><div class="selo">P3C<br>discorda</div><h1>{fmt(s["titulo"])}</h1><div class="swipe" style="color:#082F29">Deslize para ler</div>{foot(i,n)}</div>')
        elif t == "texto" and i == 3:
            a, b = s["paragrafos"]
            b = b.replace("A P3C pergunta ", "")
            out.append(f'<div class="s op">{g}{bar(i,n)}<div class="duo"><div class="a">{ic("x",70,"#082F29",2.4)}<h4>{spec.get("duo", ["O jeito comum", "A P3C pergunta"])[0]}</h4><p>{fmt(a)}</p></div>'
                       f'<div class="b">{ic("lupa",70,"#9FD3A6",2.2)}<h4 style="color:#9FD3A6">{spec.get("duo", ["O jeito comum", "A P3C pergunta"])[1]}</h4><p>{fmt(b[0].upper()+b[1:])}</p></div></div>{foot(i,n)}</div>')
        elif t == "texto" and len(s["paragrafos"]) == 1:
            out.append(f'<div class="s op">{g}{bar(i,n)}<div class="metaf">{ic(spec.get("icone", "livro"),240,"#082F29",1.4)}</div><div class="t1" style="margin-top:50px">{fmt(s["paragrafos"][0])}</div><div style="margin-top:auto"></div>{foot(i,n)}</div>')
        elif t == "texto":
            p = s["paragrafos"]
            out.append(f'<div class="s op">{g}{bar(i,n)}<div class="t1">{fmt(p[0])}</div>{"".join(f"<div class=t2>{fmt(x)}</div>" for x in p[1:])}<div style="margin-top:auto"></div>{foot(i,n)}</div>')
        else:
            out.append(fecho(s, i, n))
    return out


# 5 · estudo de caso
def estudo(spec):
    sl = spec["slides"]; n = len(sl); out = []
    fonte = spec.get("fonte", "Renata Rivetti e Instituto IDEIA, 2026")
    fonte_barras = spec.get("fonte_barras", fonte)
    kw = int(spec.get("waffle", 34))
    ficha = spec.get("ficha", [["pessoas", "1.542 adultos", "de todas as regiões do Brasil"],
                               ["calendario", "2 a 4 de outubro de 2026", "período da coleta"],
                               ["lupa", "O mês anterior", "período sobre o qual as pessoas responderam"]])
    barras = spec.get("barras", [["Celular no início e no fim do dia", "≈ 50%", 50],
                                 ["Perderam sono por causa das telas", "34,2%", 34.2]])
    nota = spec.get("nota_barras", "Proporção dos participantes")
    def waffle(k, dark=False):
        return "".join(f'<i class="{"on" if j < k else ""}"></i>' for j in range(100))
    for i, s in enumerate(sl, 1):
        t = s["tipo"]
        if t == "capa":
            out.append(f'<div class="s dark capa"><div class="eb">Estudo de caso · pesquisa</div><div style="position:absolute;right:96px;top:140px">{ic("lupa",0)}</div>'
                       f'<div class="waffle wd" style="width:400px;margin-top:80px">{waffle(kw)}</div><h1 style="font-size:84px">{fmt(s["titulo"])}</h1><div class="swipe">Deslize para ler</div>{foot(i,n)}</div>')
        elif t == "dado":
            out.append(f'<div class="s ec">{bar(i,n)}<div class="lb">O número</div><div class="ecrow" style="margin-top:auto"><div class="waffle" style="margin-top:0">{waffle(int(s.get("waffle", kw)))}</div><div class="ecbig">{html.escape(s["numero"])}</div></div>'
                       f'<div class="ecleg">{fmt(s["legenda"])}</div><div class="ecsrc">Fonte: {html.escape(s["fonte"])}</div><div style="margin-top:auto"></div>{foot(i,n)}</div>')
        elif t == "texto" and i == 3:
            linhas = "".join(f'<div>{ic(a,70)}<span>{html.escape(b)}<small>{html.escape(c)}</small></span></div>' for a, b, c in ficha)
            out.append(f'<div class="s ec">{bar(i,n)}<div class="lb">Quem foi ouvido</div><div class="ficha">{linhas}'
                       f'</div><div class="ecsrc">Fonte: {html.escape(fonte)}</div><div style="margin-top:auto"></div>{foot(i,n)}</div>')
        elif t == "texto" and i == 5:
            bs = "".join(f'<div class="barra{" b2" if k else ""}"><div class="rot"><span>{html.escape(a)}</span><span>{html.escape(b)}</span></div><div class="trilho"><div class="ench" style="width:{c}%"></div></div></div>'
                         for k, (a, b, c) in enumerate(barras))
            out.append(f'<div class="s ec">{bar(i,n)}<div class="lb">Lado a lado</div><div class="barras">{bs}'
                       f'<div class="ecleg" style="margin-top:10px">{fmt(nota)}</div>'
                       f'</div><div class="ecsrc">Fonte: {html.escape(fonte_barras)}</div><div style="margin-top:auto"></div>{foot(i,n)}</div>')
        elif t == "texto":
            icn = "olho" if i == 4 else "onda"
            out.append(f'<div class="s ec ectx">{bar(i,n)}<div class="lb">{"A leitura P3C" if i == 4 else "Para observar em você"}</div><div class="ico">{ic(icn,66)}</div>{ps(s["paragrafos"])}<div style="margin-top:auto"></div>{foot(i,n)}</div>')
        else:
            out.append(fecho(s, i, n))
    return out


# 6 · pra salvar
def salvar(spec):
    sl = spec["slides"]; n = len(sl); out = []
    cores = {"01": ("#5BA461", "ampulheta"), "02": ("#276B48", "raio"), "03": ("#082F29", "folha")}
    for i, s in enumerate(sl, 1):
        t = s["tipo"]
        if t == "capa":
            out.append(f'<div class="s dark capa"><div class="eb">Pra salvar · guia de bolso</div><div style="position:absolute;right:96px;top:110px">{ic("marcador",150,"#9FD3A6",1.4)}</div><h1>{fmt(s["titulo"])}</h1><div class="swipe">Salve e volte quando precisar</div>{foot(i,n)}</div>')
        elif t == "item":
            cor, icn = cores.get(s["num"], ("#276B48", "check"))
            qs = "".join(f'<div class="q"><i></i><span>{fmt(p)}</span></div>' for p in s["paragrafos"])
            out.append(f'<div class="s ps">{bar(i,n)}<div class="cola"><div class="fita">{ic("marcador",34,"#9FD3A6")}</div>'
                       f'<span class="chipc" style="background:{cor}">{ic(icn,30,"#F7F7F2",2)} &nbsp;{html.escape(s["titulo"])}</span>'
                       f'<h3>Guia de bolso P3C · tempo {int(s["num"])} de 3</h3>{qs}</div>{foot(i,n)}</div>')
        elif t == "texto":
            lab = "Para que serve" if i == 2 else "Como usar"
            out.append(f'<div class="s ps">{bar(i,n)}<div class="cola"><span class="chipc" style="background:#8A7A3A">{ic("folha",30,"#F7F7F2",2)} &nbsp;{lab}</span>'
                       f'<div style="margin-top:40px" class="ectx">{ps(s["paragrafos"])}</div></div>{foot(i,n)}</div>')
        else:
            out.append(fecho(s, i, n))
    return out


# 7 · notícia
def noticia(spec):
    sl = spec["slides"]; n = len(sl); out = []
    mast = f'<div class="mast"><span>Edição P3C</span><span>{spec.get("edicao", "1º dez 2026")}</span></div>'
    kick = {3: "Contexto", 4: "O padrão por trás", 5: "No seu dia a dia"}
    kick.update({int(k): v for k, v in spec.get("chamadas", {}).items()})
    for i, s in enumerate(sl, 1):
        t = s["tipo"]
        if t == "capa":
            out.append(f'<div class="s nw">{mast}{gw(spec.get("palavra_fundo", "Dezembro"),"left:60px;top:190px;font-size:210px;color:rgba(39,107,72,.10)")}<h1>{fmt(s["titulo"])}</h1><div class="sub">{spec.get("subtitulo", "O fato da semana, lido pela P3C")}</div>{foot(i,n)}</div>')
        elif t == "recorte":
            out.append(f'<div class="s nw">{mast}<div class="papel"><div class="cab"><span>{spec.get("selo_recorte", "Em pauta")}</span><span>{html.escape(s["data"])}</span></div>'
                       f'<h2>{fmt(s["manchete"])}</h2><div class="meta">{html.escape(s["veiculo"])} · {html.escape(s["data"])}</div><div class="obs">Resumo da P3C a partir da matéria. Link na legenda.</div></div>{foot(i,n)}</div>')
        elif t == "texto":
            out.append(f'<div class="s nw">{mast}<div class="col"><div class="kick">{kick.get(i,"")}</div>{ps(s["paragrafos"])}</div>{foot(i,n)}</div>')
        else:
            out.append(fecho(s, i, n))
    return out


# 8 · vitrine
def vitrine(spec):
    sl = spec["slides"]; n = len(sl); out = []
    # "objeto" troca o conteúdo da capa simulada (padrão: o livro da Inveja); "sem_foto" tira a nota de simulação
    ob = spec.get("objeto", {})
    selo = html.escape(ob.get("selo", "P3C · Edson Costa"))
    tit = html.escape(ob.get("titulo", "Inveja"))
    sub = html.escape(ob.get("sub", "o Inimigo Silencioso"))
    au = html.escape(ob.get("au", "Edson Costa"))
    eb = html.escape(spec.get("eyebrow", "Vitrine · lançamento"))
    def book(lado=False):
        return (f'<div class="book{" lado" if lado else ""}"><div class="cv"><small>{selo}</small><h3>{tit}<em>{sub}</em></h3>'
                f'<div class="au">{au}</div></div><div class="pg"></div></div>')
    nota = "" if spec.get("sem_foto") else '<div class="nota">Simulação do livro · trocar pela foto real da capa</div>'
    for i, s in enumerate(sl, 1):
        t = s["tipo"]
        if t == "capa":
            out.append(f'<div class="s vt"><div class="eb">{eb}</div>{book()}<h1 style="margin-top:70px;font-size:88px">{fmt(s["titulo"])}</h1>{nota}<div style="margin-top:auto;height:90px"></div>{foot(i,n)}</div>')
        elif t == "livro":
            out.append(f'<div class="s vt">{book(s.get("angulo") == "lado")}<div class="cap">{html.escape(s["legenda"])}{nota}</div>{foot(i,n)}</div>')
        elif t == "citacao":
            out.append(f'<div class="s vt"><div class="aspas">“</div><div class="q">{fmt(s["texto"])}</div><div class="cap" style="margin-top:0">{html.escape(s["legenda"])}</div>{foot(i,n)}</div>')
        elif t == "info":
            lin = "".join(f'<div class="lin">{fmt(x)}</div>' for x in s["linhas"])
            out.append(f'<div class="s vt"><div style="margin-top:auto">{ic(s.get("icone", "livro"),120,"#C9A96E",1.4)}</div><h1 style="margin-top:30px;font-size:96px">{html.escape(s["legenda"])}</h1><div style="margin-top:50px;width:100%">{lin}</div><div style="margin-top:auto;height:110px"></div>{foot(i,n)}</div>')
        elif t == "texto":
            pars = "".join(f'<p style="font-size:44px;line-height:1.4;font-weight:500;margin:0 0 34px;color:#F3EEE3">{fmt(x)}</p>' for x in s["paragrafos"])
            out.append(f'<div class="s vt"><div style="margin-top:auto">{ic(s.get("icone", "lupa"),110,"#C9A96E",1.4)}</div><div class="eb" style="margin-top:30px">{html.escape(s.get("kicker", ""))}</div>'
                       f'<div style="margin-top:40px;max-width:880px">{pars}</div><div style="margin-top:auto;height:110px"></div>{foot(i,n)}</div>')
        else:
            out.append(fecho(s, i, n))
    return out


# 9 · isso contra aquilo
def contra(spec):
    sl = spec["slides"]; n = len(sl); out = []
    for i, s in enumerate(sl, 1):
        t = s["tipo"]
        if t == "capa":
            a, b = s["titulo"].split(" ou ")
            if spec.get("capa_bom") == "segundo":
                out.append(f'<div class="s sp spc"><div class="m v"><div class="lab">{ic("x",40,"#8A948C",2.6)} Isso</div><h1>{fmt(a)}</h1></div>'
                           f'<div class="vs">ou</div><div class="m n"><h1>{fmt(b[0].upper()+b[1:])}</h1><div class="lab" style="position:absolute;bottom:130px;color:#9FD3A6">{ic("check",40,"#5BA461",2.6)} Aquilo</div>{foot(i,n)}</div></div>')
                continue
            out.append(f'<div class="s sp spc"><div class="m v"><div class="lab">{ic("check",40,"#276B48",2.6)} Isso</div><h1 style="color:#276B48">{fmt(a)}</h1></div>'
                       f'<div class="vs">ou</div><div class="m n"><h1>{fmt(b[0].upper()+b[1:])}</h1><div class="lab" style="position:absolute;bottom:130px;color:#9FD3A6">{ic("x",40,"#9FD3A6",2.6)} Aquilo</div>{foot(i,n)}</div></div>')
        elif t == "item":
            v, nv = s["paragrafos"]
            v = v.replace("Anestesiar: ", ""); nv = nv.replace("**Descansar:** ", "")
            out.append(f'<div class="s sp">{bar(i,n)}<div class="m v"><div class="lab"><span class="icn">{ic("x",36,"#F7F7F2",2.6)}</span>{spec.get("rotulos", ["Anestesiar", "Descansar"])[0]}</div><p>{fmt(v[0].upper()+v[1:])}</p>'
                       f'<div class="sit" style="bottom:120px">{html.escape(s["num"])} · {html.escape(s["titulo"])}</div></div>'
                       f'<div class="m n"><div class="lab"><span class="icn">{ic("check",36,"#082F29",2.6)}</span>{spec.get("rotulos", ["Anestesiar", "Descansar"])[1]}</div><p>{fmt(nv[0].upper()+nv[1:])}</p>{foot(i,n)}</div></div>')
        elif t == "texto":
            out.append(render.slide(s, i, n, v2.RODAPE))
        else:
            out.append(fecho(s, i, n))
    return out


ESTILOS = [("01-passo-a-passo", passo), ("02-lista", lista), ("03-storytelling", story), ("04-opiniao-forte", opiniao),
           ("05-estudo-de-caso", estudo), ("06-pra-salvar", salvar), ("07-noticia", noticia), ("08-vitrine", vitrine),
           ("09-isso-contra-aquilo", contra)]


def main(sel=None):
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        for nome, fn in ESTILOS:
            if sel and sel not in nome:
                continue
            if not (CASOS / nome / "spec.json").exists():
                continue
            spec = json.loads((CASOS / nome / "spec.json").read_text(encoding="utf-8"))
            od = CASOS / nome
            for f in od.glob("*.png"): f.unlink()
            for i, h in enumerate(fn(spec), 1):
                tmp = MODELO / f"_v3_{i}.html"
                tmp.write_text(f'<!doctype html><meta charset="utf-8"><style>{CSS}</style>{h}', encoding="utf-8")
                pg.goto(tmp.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(200)
                if pg.evaluate("[...document.querySelectorAll('.s')].some(e=>e.scrollHeight>e.clientHeight+2)"):
                    print(f"AVISO {nome} slide {i}: transborda")
                pg.screenshot(path=str(od / f"{i:02d}.png")); tmp.unlink()
            print(nome, "ok", flush=True)
        b.close()


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
