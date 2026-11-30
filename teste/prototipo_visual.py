#!/usr/bin/env python3
"""Protótipo das possibilidades visuais (fotos, ilustrações, recorte de jornal).
Só para aprovação do Edson; não faz parte do modelo oficial.
Uso: python3 teste/prototipo_visual.py  -> teste/prototipo/01.png ...
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent / "modelo"))
from render import CSS, MODELO  # noqa: E402
from playwright.sync_api import sync_playwright

OUT = pathlib.Path(__file__).resolve().parent / "prototipo"
N = 8

EXTRA = """
.tagop{position:absolute;right:96px;top:48px;z-index:5;background:#F2C94C;color:#082F29;font-size:22px;font-weight:800;letter-spacing:.12em;text-transform:uppercase;padding:10px 18px;border-radius:6px}
.ph{position:relative;display:flex;align-items:center;justify-content:center;text-align:center;color:#F7F7F2;font-size:26px;font-weight:600;letter-spacing:.04em;line-height:1.4;padding:40px}
.ph span{background:rgba(8,47,41,.55);padding:14px 22px;border-radius:8px;border:2px dashed rgba(247,247,242,.7)}
.full{position:absolute;inset:0}
.janela{background:radial-gradient(ellipse at 70% 25%,#F3E3B8 0%,#C9A86A 22%,#6E5A3A 48%,#2E2A22 80%)}
.retrato{background:radial-gradient(circle at 50% 38%,#B9A58C 0 16%,transparent 16.5%),radial-gradient(ellipse at 50% 95%,#5E6B62 0 38%,transparent 38.5%),linear-gradient(160deg,#D8D2C4,#9AA39A)}
.overlay{position:absolute;inset:0;background:linear-gradient(180deg,rgba(8,47,41,.15) 0%,rgba(8,47,41,.55) 45%,#082F29 82%)}
.capafoto{color:#F7F7F2}
.capafoto h1{position:relative;font-size:92px;line-height:1.05;font-weight:800;margin-top:auto}
.capafoto h1 em{font-style:normal;color:#9FD3A6}
.capafoto .swipe,.capafoto .eb{position:relative}.capafoto .foot{z-index:3}
.topo{height:560px;margin:-110px -96px 56px;border-radius:0}
.split{padding:0}
.split .metade{height:50%;padding:90px 96px 0;position:relative}
.split .velho{background:#E6E8E2;color:#3C493F}
.split .novo{background:#082F29;color:#F7F7F2}
.split .lab{display:flex;align-items:center;gap:20px;font-size:30px;font-weight:800;letter-spacing:.16em;text-transform:uppercase}
.split .ico{width:64px;height:64px;border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:40px;font-weight:800}
.split .velho .ico{background:#B9BFB6;color:#F7F7F2}
.split .novo .ico{background:#5BA461;color:#082F29}
.split p{font-size:46px;line-height:1.3;font-weight:600;margin-top:36px}
.split .velho p{font-weight:500}
.split h3{position:absolute;left:96px;right:96px;top:110px;font-size:24px;font-weight:700;letter-spacing:.16em;text-transform:uppercase;opacity:.7}
.split .foot{color:#9FD3A6}
.camadas{display:flex;flex-direction:column;gap:0;margin-top:40px}
.cam{display:flex;align-items:center;gap:40px}
.cam .forma{width:300px;height:120px;transform:skewX(-18deg);border-radius:18px;display:flex;align-items:center;justify-content:center}
.cam .forma b{transform:skewX(18deg);color:#F7F7F2;font-size:30px;letter-spacing:.14em;text-transform:uppercase}
.cam p{font-size:38px;line-height:1.3;font-weight:600;color:#082F29;flex:1}
.cam p small{display:block;font-size:28px;font-weight:500;color:#3C493F;margin-top:6px}
.seta{font-size:54px;color:#5BA461;margin:10px 0 10px 120px;line-height:1}
.topicos{list-style:none;padding:0;margin-top:36px}
.topicos li{font-size:42px;line-height:1.3;font-weight:600;color:#082F29;padding:26px 0;border-bottom:2px solid #D9DDD5;display:flex;gap:28px}
.topicos li:before{content:"→";color:#5BA461;font-weight:800}
.jornal{background:#E9E4D8;justify-content:center}
.papel{background:#FBF8F0;padding:56px 56px 64px;box-shadow:0 22px 50px rgba(8,47,41,.18);transform:rotate(-1.6deg);font-family:"Liberation Serif","DejaVu Serif",serif;color:#1d1d1b;clip-path:polygon(0 1.5%,4% 0,9% 1.2%,15% .2%,22% 1.4%,30% .3%,38% 1.1%,47% 0,55% 1.3%,63% .2%,71% 1.2%,80% .1%,88% 1.4%,95% .3%,100% 1%,100% 98.6%,96% 100%,89% 98.8%,82% 99.8%,74% 98.7%,66% 99.9%,58% 98.6%,49% 99.8%,41% 98.7%,33% 99.9%,25% 98.8%,17% 99.8%,9% 98.7%,3% 99.9%,0 98.5%)}
.papel .cab{display:flex;justify-content:space-between;border-bottom:3px double #1d1d1b;padding-bottom:12px;font-size:22px;letter-spacing:.2em;text-transform:uppercase;font-family:M,sans-serif;font-weight:700}
.papel h2{font-size:66px;line-height:1.08;font-weight:700;margin:34px 0 22px}
.papel .linha{font-size:32px;line-height:1.4;font-style:italic;color:#444;border-bottom:1px solid #bbb;padding-bottom:26px}
.papel .cols{columns:2;column-gap:40px;margin-top:26px;font-size:27px;line-height:1.45;text-align:left;color:#333}
.papel .meta{margin-top:30px;font-family:M,sans-serif;font-size:22px;font-weight:700;letter-spacing:.08em;text-transform:uppercase;color:#276B48}
.livro{width:420px;height:600px;margin:0 auto;border-radius:6px 16px 16px 6px;background:linear-gradient(90deg,#062520 0 6%,#082F29 6%);box-shadow:24px 30px 50px rgba(8,47,41,.35);display:flex;flex-direction:column;justify-content:space-between;padding:56px 44px;color:#F7F7F2;border:3px dashed rgba(247,247,242,.6)}
.livro b{font-size:42px;line-height:1.1;color:#F7F7F2}
.livro small{font-size:22px;letter-spacing:.14em;text-transform:uppercase;color:#9FD3A6}
"""


def foot(q, i):
    return f'<div class="foot"><span>{q}</span><span>{i}/{N}</span></div>'


def bar(i):
    return f'<div class="bar" style="width:{round(1080*i/N)}px"></div>'


SLIDES = [
    # 1 · Opção 1: foto do Edson (storytelling)
    f'''<div class="s light">{bar(1)}<div class="tagop">Opção 1 · foto sua</div>
    <div class="ph retrato topo"><span>AQUI ENTRA UMA FOTO SUA<br>no consultório, luz natural</span></div>
    <div class="eb">Storytelling</div>
    <h1 style="font-size:70px;line-height:1.08;font-weight:800;color:#082F29;margin-top:28px">O que duas décadas de consultório me ensinaram sobre <em style="font-style:normal;color:#5BA461">repetição</em></h1>
    {foot("P3C", 1)}</div>''',
    # 2 · Opção 1: vitrine de livro
    f'''<div class="s light" style="justify-content:center">{bar(2)}<div class="tagop">Opção 1 · foto sua</div>
    <div class="livro"><small>Foto real do seu livro</small><b>Capa do livro<br>aqui</b><small>Edson Costa</small></div>
    <p style="text-align:center;font-size:40px;font-weight:700;color:#082F29;margin-top:60px">Vitrine: o livro em uso, na mesa, na mão de alguém</p>
    {foot("P3C", 2)}</div>''',
    # 3 · Opção 2: capa com foto de banco
    f'''<div class="s capafoto"><div class="ph janela full"></div><div class="overlay"></div>
    <div class="tagop">Opção 2 · banco de imagens</div>
    <div class="eb" style="color:#9FD3A6">Termômetro Emocional</div>
    <div class="ph" style="position:absolute;left:96px;right:96px;top:300px;padding:0"><span>Foto: janela com sombra de luz (Unsplash, licença livre)</span></div>
    <h1>O cansaço que não passa com <em>descanso</em></h1><div class="swipe">Deslize para ler</div>{foot("Termômetro Emocional", 3)}</div>''',
    # 4 · Opção 2: faixa de foto em slide interno
    f'''<div class="s light txt">{bar(4)}<div class="tagop">Opção 2 · banco de imagens</div>
    <div class="ph janela topo"><span>Faixa de foto de atmosfera<br>(mãos, janela, rua), sem rosto em sofrimento</span></div>
    <p>Fim de semana, férias, noite bem dormida, e o peso continua.</p>
    <p>Às vezes o que cansa é o esforço constante de se manter no <b>controle</b>.</p>
    {foot("Termômetro Emocional", 4)}</div>''',
    # 5 · Opção 3: tela dividida
    f'''<div class="s split">{bar(5)}<div class="tagop" style="top:30px">Opção 3 · ilustração da marca</div>
    <div class="metade velho"><h3>A ansiedade antes de uma reunião</h3><div class="lab" style="margin-top:110px"><span class="ico">✕</span>Aliviar</div>
    <p>Respirar fundo e tomar um café antes de entrar.</p></div>
    <div class="metade novo"><div class="lab"><span class="ico">✓</span>Entender</div>
    <p>Notar que ela aparece sempre que alguém vai avaliar você, e perguntar desde quando isso pesa tanto.</p>
    {foot("P3C", 5)}</div></div>''',
    # 6 · Opção 3: camadas ilustradas
    f'''<div class="s light">{bar(6)}<div class="tagop">Opção 3 · ilustração da marca</div>
    <div class="eb" style="margin-top:60px">Leitura P3C</div>
    <h2 style="font-size:64px;line-height:1.08;font-weight:800;color:#082F29;margin-top:20px">Como um padrão se forma</h2>
    <div class="camadas">
      <div class="cam"><div class="forma" style="background:#5BA461"><b>Origem</b></div><p>Onde se aprendeu<small>infância</small></p></div>
      <div class="seta">↓</div>
      <div class="cam"><div class="forma" style="background:#276B48"><b>Formato</b></div><p>Como se fixou<small>adolescência e juventude</small></p></div>
      <div class="seta">↓</div>
      <div class="cam"><div class="forma" style="background:#082F29"><b>Excesso</b></div><p>Onde transborda<small>vida adulta</small></p></div>
    </div>{foot("Leitura P3C", 6)}</div>''',
    # 7 · Opção 3: tópicos com seta (estudo de caso)
    f'''<div class="s light">{bar(7)}<div class="tagop">Opção 3 · ilustração da marca</div>
    <div class="num" style="margin-top:auto;font-size:170px">2 em 3</div>
    <h2 style="font-size:52px;line-height:1.15;font-weight:800;color:#082F29;margin-top:20px">O que a pesquisa mostrou</h2>
    <ul class="topicos"><li>Preferem parcelar na Black Friday</li><li>Vale para todas as faixas de renda</li><li>8 em cada 10 famílias já têm dívida</li></ul>
    <div class="src">Fonte: Serasa Experian, 29/10/2026 · CNC, out/2026</div><div style="margin-top:auto"></div>{foot("Termômetro Emocional", 7)}</div>''',
    # 8 · Opção 4: recorte de jornal
    f'''<div class="s jornal">{bar(8)}<div class="tagop">Opção 4 · recorte de jornal</div>
    <div class="papel"><div class="cab"><span>Aconteceu esta semana</span><span>28 nov 2026</span></div>
    <h2>Na Black Friday, parcelar virou o jeito preferido de comprar</h2>
    <div class="linha">Dois em cada três consumidores mais propensos a comprar na data preferem dividir o pagamento.</div>
    <div class="cols">A preferência pelo crédito parcelado aparece em todas as faixas de renda pesquisadas. Ao mesmo tempo, a maior parte das famílias já convive com alguma dívida, o que torna cada nova parcela um compromisso a mais no orçamento do ano seguinte.</div>
    <div class="meta">Serasa Experian · 29/10/2026 · resumo da P3C, link na legenda</div></div>
    {foot("Reflexões do Nosso Tempo", 8)}</div>''',
]


def main():
    OUT.mkdir(exist_ok=True)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": 1080, "height": 1350}, device_scale_factor=1)
        for i, html in enumerate(SLIDES, 1):
            tmp = MODELO / f"_proto_{i}.html"
            tmp.write_text(f'<!doctype html><meta charset="utf-8"><style>{CSS}{EXTRA}</style>{html}', encoding="utf-8")
            pg.goto(tmp.as_uri())
            pg.evaluate("document.fonts.ready")
            pg.wait_for_timeout(200)
            if pg.evaluate("[...document.querySelectorAll('.s')].some(e=>e.scrollHeight>e.clientHeight+2)"):
                print(f"AVISO: slide {i} transbordando")
            pg.screenshot(path=str(OUT / f"{i:02d}.png"))
            tmp.unlink()
        b.close()
    print(f"{len(SLIDES)} slides em {OUT}")


if __name__ == "__main__":
    main()
