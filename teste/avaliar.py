#!/usr/bin/env python3
"""Teste automático de um carrossel P3C contra REGRAS.md e estilo/ESTILO-P3C.md.

Uso: python3 teste/avaliar.py posts/<pasta> [--render]
  --render  gera os PNGs de novo e acusa transbordo de texto.
Saída: lista de ERRO (reprova) e AVISO (revisar). Código de saída 1 se houver ERRO.
"""
import json, re, sys, pathlib, subprocess, unicodedata

RAIZ = pathlib.Path(__file__).resolve().parent.parent
TIPOS = {"estudo de caso", "notícia", "passo a passo", "lista", "pra salvar",
         "isso contra aquilo", "opinião forte", "storytelling", "vitrine"}
CTA = "Agende sua primeira conversa"
FECHO_LEGENDA = "Agende sua primeira conversa pelo link na bio."

PROIBIDO = [  # (regex, motivo) -> ERRO
    (r"[—–]", "travessão"),
    (r"\bcura(r|do|da)?\b", '"cura"'),
    (r"\bpsicólog[oa]\b", '"psicólogo"'),
    (r"\bvocê é\b", '"você é…" como rótulo'),
    (r"\b(últimas vagas|só hoje|corra|não perca|urgente|vagas limitadas|garantid[oa]|garantia de)\b", "gatilho de urgência ou promessa"),
    (r"\bnão é [^.!?]{1,60}?,\s*é\b", '"não é X, é Y"'),
    (r"\bnão porque [^.!?]{1,60}?,\s*mas porque\b", '"não porque X, mas porque Y"'),
    (r"\b(quarta camada|quatro camadas|4 camadas)\b", "distorce o método: a P3C tem três camadas"),
]
SUSPEITO = [  # -> AVISO
    (r"\b(leia de novo|concorda\?|descubra o poder|vamos juntos|let that sink)\b", "frase feita"),
    (r"\b(resultado garantido|transforme sua vida|em \d+ dias)\b", "possível promessa de resultado"),
    (r"\b(paciente|cliente) [A-ZÁÉÍÓÚ][a-z]+", "possível nome de paciente"),
    (r"\b\w+\?\s+[A-ZÁÉÍÓÚ]\w*[.!]", "pergunta respondida por si mesma"),
    (r"\bnão é [^.!?]{1,60}[.!?]\s+[^.!?]{0,25}\bé\b", '"não é X" com o "é Y" na frase seguinte'),
    (r"\bnão [^.!?]{1,60}[.!?]\s+(Ela|Ele|Isso|Elas|Eles)\b", '"não X. Ele/Ela Y" (contraste em duas frases)'),
    (r"\b(já muda|muda o caminho|muda tudo|permite mudar|mexe na estrutura|vai mudar|resolve)\b", "promessa suave de resultado"),
    (r"\b(mande para|mande pra|compartilhe|marque alguém|siga o perfil)\b", "pedido extra (o fecho tem um pedido só)"),
    (r"\b(abre a porta|apagando (o mesmo )?incêndio|virar a chave|sair da zona de conforto)\b", "frase feita"),
    (r"(?-i:(?<=[a-zà-ÿ,] )[a-zà-ÿ]{3,}: [a-zà-ÿ])", "revelação com dois-pontos"),
]
TRINCA = re.compile(r"[\wÀ-ÿ][\wÀ-ÿ ]{0,30}, [\wÀ-ÿ][\wÀ-ÿ ]{0,30},? (e|ou) [\wÀ-ÿ]+", re.I)
DESTAQUE = re.compile(r"\*\*?([^*]+)\*\*?")
LIMITES_TIPO = {  # tipo: (mín, máx) de slides
    "estudo de caso": (7, 7), "notícia": (6, 7), "passo a passo": (7, 8), "lista": (7, 8),
    "pra salvar": (7, 8), "isso contra aquilo": (7, 7), "opinião forte": (6, 6),
    "storytelling": (7, 7), "vitrine": (6, 6)}
EMOJI = re.compile("[\U0001F300-\U0001FAFF☀-➿]")


def limpa(t):
    return re.sub(r"\*+", "", t)


def palavras(t):
    return len(re.findall(r"[\wÀ-ÿ]+(?:[-'][\wÀ-ÿ]+)*", limpa(t)))


def texto_slide(s):
    partes = [s.get(k, "") for k in ("titulo", "legenda", "manchete", "citacao", "aforismo", "numero")]
    partes += s.get("paragrafos", [])
    return " ".join(p for p in partes if p)


def avaliar(pasta, render=False):
    pasta = pathlib.Path(pasta).resolve()
    erros, avisos = [], []
    E, A = erros.append, avisos.append
    spec_p = pasta / "spec.json"
    if not spec_p.exists():
        return [f"falta {spec_p.name}"], []
    spec = json.loads(spec_p.read_text(encoding="utf-8"))
    slides, quadro = spec.get("slides", []), spec.get("quadro", "")
    n = len(slides)

    # estrutura
    if not 6 <= n <= 8:
        E(f"{n} slides; o carrossel precisa ter de 6 a 8")
    if not slides or slides[0].get("tipo") != "capa":
        E("o slide 1 precisa ser a capa")
    if not slides or slides[-1].get("tipo") != "fecho":
        E("o último slide precisa ser o fecho")
    tipo_c = spec.get("tipo_carrossel")
    if not tipo_c:
        E('spec sem "tipo_carrossel" (um dos 9 tipos)')
    elif tipo_c.lower() not in TIPOS:
        E(f'tipo_carrossel desconhecido: "{tipo_c}"')
    else:
        lo, hi = LIMITES_TIPO[tipo_c.lower()]
        if not lo <= n <= hi:
            E(f"o tipo {tipo_c} pede de {lo} a {hi} slides; há {n}")
        itens = [s for s in slides if s.get("tipo") == "item"]
        if tipo_c.lower() == "lista" and not 5 <= len(itens) <= 6:
            E(f"lista com {len(itens)} itens (5 a 6)")
        if tipo_c.lower() == "pra salvar":
            for s in itens:
                if not 3 <= len(s.get("paragrafos", [])) <= 4:
                    E(f'seção "{s.get("titulo")}" com {len(s.get("paragrafos", []))} itens (3 a 4)')
    if len(spec.get("capas_alternativas", [])) < 2:
        E('spec sem as 2 "capas_alternativas"')

    # quadro
    tipos = [s.get("tipo") for s in slides]
    q = unicodedata.normalize("NFKD", quadro).encode("ascii", "ignore").decode().lower()
    if "termometro" in q and "dado" not in tipos:
        E("Termômetro Emocional precisa de um slide dado")
    if "reflexoes" in q and "recorte" not in tipos:
        E("Reflexões do Nosso Tempo precisa do slide recorte")
    if "leitura p3c" in q:
        cam = [s.get("camada", "").lower() for s in slides if s.get("tipo") == "camada"]
        if cam != ["origem", "formato", "excesso"]:
            E(f"Leitura P3C precisa de 3 slides camada na ordem Origem, Formato, Excesso (achei {cam})")

    # slides
    todo_texto = []
    for i, s in enumerate(slides, 1):
        t = texto_slide(s)
        todo_texto.append(t)
        w = palavras(t)
        if s.get("tipo") == "capa":
            if w > 12:
                E(f"capa com {w} palavras (máx. 12)")
            if not re.search(r"(?<!\*)\*[^*]+\*(?!\*)", s.get("titulo", "")):
                E("capa sem *destaque*")
            if re.match(r"\s*(olá|oi|bom dia|boa tarde|ei)\b", limpa(s.get("titulo", "")), re.I):
                E("capa começa com saudação")
        elif s.get("tipo") == "fecho":
            if s.get("cta") != CTA:
                E(f'fecho com CTA "{s.get("cta")}"; o padrão é "{CTA}"')
        elif w > 45:
            E(f"slide {i} com {w} palavras (máx. 45)")
        if s.get("tipo") == "recorte" and s.get("citacao") and palavras(s["citacao"]) >= 15:
            E(f"slide {i}: citação com 15 palavras ou mais")
        if s.get("tipo") == "dado" and not s.get("fonte"):
            E(f"slide {i}: dado sem fonte")
        if EMOJI.search(t):
            E(f"slide {i} com emoji")
        dests = DESTAQUE.findall(t)
        if len(dests) > 1:
            A(f"slide {i} com {len(dests)} destaques (o padrão é um)")
        for d in dests:
            if palavras(d) > 3:
                A(f'slide {i}: destaque longo demais ("{d}"); destaque uma palavra')
        if s.get("tipo") == "fecho" and not dests:
            A("fecho sem *destaque* no aforismo")

    # legenda
    leg_p = pasta / "legenda.txt"
    leg = leg_p.read_text(encoding="utf-8").strip() if leg_p.exists() else ""
    if not leg:
        E("falta legenda.txt")
    else:
        blocos = [b.strip() for b in re.split(r"\n\s*\n", leg) if b.strip()]
        corpo = [b for b in blocos if not re.match(r"(fontes?:|agende|#)", b, re.I)]
        if not 3 <= len(corpo) <= 5:
            E(f"legenda com {len(corpo)} parágrafos de texto (3 a 5)")
        if FECHO_LEGENDA not in leg:
            E(f'legenda sem "{FECHO_LEGENDA}"')
        tags = re.findall(r"#\w+", leg)
        if not 5 <= len(tags) <= 8:
            E(f"{len(tags)} hashtags (5 a 8)")
        if "#psicologiadastrescamadas" not in tags:
            E("falta #psicologiadastrescamadas")
        if len(EMOJI.findall(leg)) > 1:
            E("legenda com mais de um emoji")
        if ("termometro" in q or "reflexoes" in q) and not re.search(r"fontes?:.*https?://", leg, re.I | re.S):
            E("legenda sem fonte com link")
        capa = limpa(slides[0].get("titulo", "")).lower() if slides else ""
        if capa and corpo and capa[:25] in corpo[0].lower():
            A("a primeira frase da legenda repete a capa")
        todo_texto.append(leg)

    # palavras e frases proibidas
    junto = "\n".join(todo_texto)
    for rx, motivo in PROIBIDO:
        for m in re.finditer(rx, junto, re.I):
            E(f'{motivo}: "{m.group(0)}"')
    for rx, motivo in SUSPEITO:
        for m in re.finditer(rx, junto, re.I if "A-Z" not in rx else 0):
            A(f'{motivo}: "{m.group(0)}"')

    trincas = sum(len(TRINCA.findall(t)) for t in todo_texto)
    if trincas > 1:
        A(f"{trincas} enumerações de três itens (máx. uma trinca por peça)")

    # fontes
    if any(t in tipos for t in ("dado", "recorte")) or "termometro" in q or "reflexoes" in q:
        f = pasta / "fontes.md"
        ftxt = f.read_text(encoding="utf-8") if f.exists() else ""
        if "http" not in ftxt:
            E("fontes.md ausente ou sem URL")
        else:
            for s in slides:
                if s.get("tipo") in ("dado", "recorte"):
                    ref = (s.get("fonte") or s.get("veiculo") or "").split(",")[0].strip()
                    for trecho in [ref] + re.findall(r",\s*([^,]+?),\s*\d", s.get("fonte", "")):
                        if trecho and trecho.lower() not in ftxt.lower():
                            E(f'"{trecho}" aparece no slide mas não no fontes.md')
            for num in re.findall(r"\d+(?:,\d+)?%", leg):
                if num not in ftxt:
                    A(f"{num} da legenda não aparece no fontes.md")

    # render e PNGs
    if render:
        r = subprocess.run([sys.executable, str(RAIZ / "modelo/render.py"), str(spec_p)],
                           capture_output=True, text=True)
        for linha in (r.stdout + r.stderr).splitlines():
            if "AVISO" in linha or "Error" in linha:
                E(linha.strip())
    pngs = sorted(pasta.glob("[0-9][0-9].png"))
    if len(pngs) != n:
        E(f"{len(pngs)} PNGs para {n} slides")
    try:
        from PIL import Image
        for p in pngs:
            if Image.open(p).size != (1080, 1350):
                E(f"{p.name} não tem 1080 x 1350")
    except ImportError:
        A("PIL ausente; tamanho dos PNGs não conferido")
    return erros, avisos


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    total = 0
    for pasta in args:
        erros, avisos = avaliar(pasta, "--render" in sys.argv)
        nome = pathlib.Path(pasta).name
        print(f"\n== {nome}: {'REPROVADO' if erros else 'APROVADO'} ({len(erros)} erro(s), {len(avisos)} aviso(s))")
        for e in erros:
            print("  ERRO  ", e)
        for a in avisos:
            print("  AVISO ", a)
        total += len(erros)
    sys.exit(1 if total else 0)
