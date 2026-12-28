#!/usr/bin/env python3
"""Versão em vídeo (1080x1920) de um carrossel P3C, com movimento suave na tipografia.

Aprovada por Edson Costa em 19/12/2026: o fundo de cada slide fica parado, as palavras
entram uma a uma subindo de leve, a palavra em destaque acende por último, a palavra de
fundo desliza devagar e o texto se apaga antes do próximo slide (sem corte seco).
Uso no TikTok e no YouTube Shorts. O Instagram segue com o carrossel em PNG.

Uso: python3 teste/animar.py posts/<pasta> [--mudo]
Lê spec.json e os PNG da pasta (para a cor das faixas) e grava video.mp4 na mesma pasta,
com a trilha própria de teste/trilha.py (a variação muda a cada post). --mudo: sem música.
"""
import json, pathlib, shutil, subprocess, sys, tempfile
from collections import Counter

T = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(T))
import estilos_v3 as v3  # noqa: E402
import trilha  # noqa: E402
from PIL import Image  # noqa: E402
from playwright.sync_api import sync_playwright  # noqa: E402

FPS = 30
MUDO = False
FUNDE = 0.3  # dissolve entre slides (só o fundo muda; o texto já saiu)
POR_TIPO = {"passo a passo": v3.passo, "lista": v3.lista, "storytelling": v3.story, "opinião forte": v3.opiniao,
            "estudo de caso": v3.estudo, "pra salvar": v3.salvar, "notícia": v3.noticia, "vitrine": v3.vitrine,
            "isso contra aquilo": v3.contra}

ANIM = """
html,body{margin:0;width:1080px;height:1920px;overflow:hidden}
#wrap{position:absolute;top:285px;left:0;width:1080px;height:1350px}
.w{display:inline-block;opacity:0;animation:up .55s cubic-bezier(.2,.7,.2,1) forwards paused}
.polar span.w{position:static}
@keyframes up{from{opacity:0;transform:translateY(26px)}to{opacity:1;transform:none}}
.blk{opacity:0}
@keyframes fade{from{opacity:0}to{opacity:1}}
.gw{animation:drift 8s linear forwards paused}
@keyframes drift{from{translate:0 0}to{translate:-70px 0}}
.op b{background-repeat:no-repeat;background-size:0% 100%;animation:hl .6s ease forwards paused}
@keyframes hl{from{background-size:0% 100%}to{background-size:100% 100%}}
.out{animation:out .35s ease forwards paused}
@keyframes out{from{opacity:1}to{opacity:0}}
"""

# Prepara um slide e devolve a duração (s), calculada pelo número de palavras.
PREP = """(ultimo)=>{
 const s=document.querySelector('.s'); let k=0;
 const fixo='.foot,.gw,.dots,.bar';
 const skip=e=>e.closest(fixo+',svg,.selo,.trilha,.cta');
 const wk=document.createTreeWalker(s,NodeFilter.SHOW_TEXT); const ns=[];
 while(wk.nextNode()){const n=wk.currentNode; if(n.textContent.trim()&&!skip(n.parentElement)) ns.push(n)}
 const total=ns.reduce((a,n)=>a+n.textContent.trim().split(/\\s+/).length,0);
 const D=Math.max(3.6,Math.min(8,2.2+0.17*total));
 const passo=Math.min(0.06,(D-2.4)/Math.max(total,1));
 const sps=[];
 for(const n of ns){const f=document.createDocumentFragment();
  for(const p of n.textContent.split(/(\\s+)/)){ if(!p) continue;
   if(/^\\s+$/.test(p)){f.appendChild(document.createTextNode(p)); continue}
   const sp=document.createElement('span'); sp.className='w'; sp.textContent=p;
   sp.style.animationDelay=(0.3+k*passo)+'s'; k++; f.appendChild(sp)}
  n.parentNode.replaceChild(f,n)}
 const fim=0.3+k*passo+0.45;
 s.querySelectorAll('b').forEach(b=>b.style.animationDelay=fim+'s');
 const blocos=[...s.querySelectorAll('svg,img,.selo,.cta')].filter(e=>!e.closest(fixo)&&!(e.parentElement&&e.parentElement.closest('svg,.selo')));
 const sai=ultimo?'':', out .35s ease '+(D-0.4)+'s forwards paused';
 blocos.forEach((e,i)=>{e.classList.add('blk'); const d=e.matches('.cta')?fim+0.2:0.1+i*0.15; e.style.animation='fade .7s ease '+d+'s forwards paused'+sai});
 if(!ultimo) [...s.children].filter(e=>!e.matches(fixo)&&!e.classList.contains('blk')).forEach(e=>{e.classList.add('out'); e.style.animationDelay=(D-0.4)+'s'});
 return ultimo?D+1.2:D}"""
SET = "(t)=>document.getAnimations().forEach(a=>{a.pause(); a.currentTime=t*1000})"


def cor_borda(png):
    im = Image.open(png).convert("RGB")
    def moda(y): return Counter(list(im.crop((0, y, im.width, y + 1)).tobytes()[k:k + 3] for k in range(0, im.width * 3, 3))).most_common(1)[0][0]
    return "rgb(%d,%d,%d)" % tuple(moda(24)), "rgb(%d,%d,%d)" % tuple(moda(im.height - 1))  # y=24: abaixo da barra de progresso


def main(pasta):
    pasta = pathlib.Path(pasta).resolve()
    spec = json.loads((pasta / "spec.json").read_text(encoding="utf-8"))
    slides = POR_TIPO[spec["tipo_carrossel"]](spec)
    tmpd = pathlib.Path(tempfile.mkdtemp())
    segs = []
    with sync_playwright() as p:
        b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
        for i, h in enumerate(slides, 1):
            cima, baixo = cor_borda(pasta / f"{i:02d}.png")
            fundo = f"body{{background:linear-gradient({cima} 0 50%,{baixo} 50% 100%)}}"
            arq = v3.MODELO / f"_anim_{i}.html"
            arq.write_text(f'<!doctype html><meta charset="utf-8"><style>{v3.CSS}{ANIM}{fundo}</style><div id="wrap">{h}</div>', encoding="utf-8")
            pg.goto(arq.as_uri()); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(150)
            D = pg.evaluate(PREP, i == len(slides))
            fd = tmpd / f"s{i:02d}"; fd.mkdir()
            for f in range(int(round(D * FPS))):
                pg.evaluate(SET, f / FPS); pg.screenshot(path=str(fd / f"{f:04d}.png"))
            arq.unlink()
            seg = tmpd / f"s{i:02d}.mp4"
            subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-framerate", str(FPS), "-i", str(fd / "%04d.png"),
                            "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", str(seg)], check=True)
            segs.append((seg, D))
        b.close()
    # junta os slides com um dissolve curto (o texto já saiu, então só o fundo se funde)
    entradas, filtro, off, ant = [], [], 0.0, "0:v"
    for seg, _ in segs:
        entradas += ["-i", str(seg)]
    for j in range(1, len(segs)):
        off += segs[j - 1][1] - FUNDE
        filtro.append(f"[{ant}][{j}:v]xfade=transition=fade:duration={FUNDE}:offset={off:.3f}[x{j}]")
        ant = f"x{j}"
    total = sum(d for _, d in segs) - FUNDE * (len(segs) - 1)
    saida = pasta / "video.mp4"
    # trilha própria (teste/trilha.py), variação fixa por post; --mudo deixa sem música
    if MUDO:
        audio = ["-f", "lavfi", "-t", f"{total:.3f}", "-i", "anullsrc=r=44100:cl=stereo"]; af = []
    else:
        wav = tmpd / "trilha.wav"; trilha.gerar(total, pasta.name, wav)
        audio = ["-i", str(wav)]; af = ["-af", "loudnorm=I=-18:TP=-2:LRA=7"]
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *entradas, *audio,
                    "-filter_complex", ";".join(filtro) if filtro else "[0:v]null[x0]",
                    "-map", f"[{ant}]", "-map", f"{len(segs)}:a", *af, "-shortest", "-ar", "44100",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                    "-c:a", "aac", "-movflags", "+faststart", str(saida)], check=True)
    shutil.rmtree(tmpd)
    print(f"{saida} · {len(segs)} slides · {total:.1f} s")


if __name__ == "__main__":
    MUDO = "--mudo" in sys.argv
    main([a for a in sys.argv[1:] if not a.startswith("--")][0])
