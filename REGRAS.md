# Fábrica de carrosséis P3C · regras de produção

Aprovado por Edson Costa em 26/11/2026. Nada aqui muda sem a aprovação dele.

## 1. Calendário

| Dia da postagem | Quadro | Ponto de partida | Leitura P3C |
|---|---|---|---|
| Terça | Termômetro Emocional | Pesquisa ou dado recente sobre comportamento e saúde emocional | Indireta, por associação |
| Quinta | Reflexões do Nosso Tempo | Evento ou escândalo relevante da semana | Indireta, por associação |
| Sábado | Leitura P3C | Um padrão que apareceu na semana | Direta: Origem → Formato → Excesso |

- A tarefa roda na véspera (segunda, quarta e sexta, à tarde) e deixa o post como RASCUNHO no Metricool para as 09:00 do dia seguinte.
- Segunda, quarta e sexta são os dias de postagem do próprio Edson; a fábrica não posta nesses dias.
- Nada é publicado sem o OK do Edson. Ele aprova no Metricool.
- Indireta = os conceitos da P3C guiam a análise, mas o tripé não precisa ser nomeado. Termos como padrão, estrutura, origem e camada são bem-vindos.
- Direta = um slide de camada para Origem, um para Formato e um para Excesso (tipo "camada" no render).

## 2. Pesquisa

- Busca na web da semana corrente (últimos 7 dias). Fontes: veículos jornalísticos reconhecidos, universidades, institutos de pesquisa e órgãos oficiais.
- Conferir o dado em pelo menos duas fontes ou na fonte primária. Na dúvida, não usar.
- Guardar no `fontes.md` do post: título, veículo, data e URL.
- Não repetir tema de `temas_usados.md` das últimas 8 semanas.

## 3. Regras éticas (fixas)

1. Analisar o fenômeno, nunca a pessoa. É proibido atribuir Formato de Funcionamento, diagnóstico ou leitura psicológica a uma pessoa real.
2. Pessoas comuns nunca são citadas pelo nome. Figuras públicas aparecem só no fato noticiado.
3. Ficam de fora: suicídio, detalhes de violência, casos com menores, tragédias em curso e disputa político-partidária.
4. A P3C não toma lado no escândalo. Ela lê o padrão humano por trás.
5. Sem evento que passe no filtro, a quinta vira tema atemporal do mesmo quadro.

Nunca usar: "cura", promessa de resultado, "você é…" como rótulo, "psicólogo" para o Edson, gatilhos de escassez ou urgência, nome ou depoimento de paciente.

## 4. Direitos autorais

- Proibido: print ou foto da matéria, foto da reportagem ou logo do veículo.
- O slide "recorte" é um recorte de jornal RECRIADO (papel, borda rasgada, serifa, coluna): manchete reescrita com palavras próprias, ou uma citação de no máximo uma linha (menos de 15 palavras) entre aspas, mais veículo e data como crédito.
- O link da matéria vai na legenda.
- Imagens (aprovado pelo Edson em 30/11/2026):
  - elementos gráficos próprios da marca (ícones, formas, ilustrações);
  - fotos da Unsplash com licença livre (nunca Unsplash+), buscadas pelo conector da Unsplash e registradas com o download;
  - fotos enviadas pelo Edson (storytelling e vitrine).
- Fotos da Unsplash: nada de rosto em sofrimento, crise, choro, hospital, remédio ou violência; preferir objetos, mãos, cenas e ambientes; nenhuma pessoa identificável como se fosse paciente.
- Crédito na legenda: "Foto: Nome do autor / Unsplash". Registrar autor e link em fontes.md.

## 5. Voz e texto

Ler `contexto/product-marketing.md` antes de escrever.

- Autoridade acessível; direta e aforística; cuidadosa; parceria (o paciente constrói, o terapeuta acompanha).
- Todo texto (slides, legenda, recorte) passa pela skill **humanizer**. Se a skill não estiver disponível, aplicar à mão o checklist abaixo.

Checklist anti-IA:
- Sem "não é X, é Y" / "não porque X, mas porque Y". Dizer Y direto.
- Sem listas de negação ("sem X, sem Y, sem Z").
- Sem travessão (—). Usar ponto ou vírgula.
- No máximo uma trinca por peça.
- Sem pergunta respondida por si mesma ("O resultado? …") e sem revelação com dois-pontos.
- Sem frases feitas ("descubra o poder", "vamos juntos", "leia de novo", "concorda?").
- Sem emoji como marcador; no máximo um emoji na legenda, se natural.
- Frases curtas, mas com parágrafos normais, sem uma frase por linha o texto inteiro.
- Palavras concretas no lugar de abstrações infladas.

## 6. Estrutura do carrossel

- De 6 a 8 slides. 1 capa (gancho), desenvolvimento e 1 fecho com aforismo, CTA e logo.
- Capa: até 12 palavras e um *destaque*.
- Slides internos: até 45 palavras cada.
- CTA padrão: "Agende sua primeira conversa". O "link na bio" fica na legenda.
- Terça: usar o slide "dado" com a fonte.
- Quinta: usar o slide "recorte".
- Sábado: 3 slides "camada".
- Gerar com `python3 modelo/render.py posts/<pasta>/spec.json`. Se aparecer AVISO de transbordo, encurtar o texto e gerar de novo.
- Olhar cada PNG antes de enviar.

## 7. Legenda

- De 3 a 5 parágrafos curtos; primeira linha forte.
- Para pesquisa e evento: "Fonte: veículo, data" e o link.
- Fecho: "Agende sua primeira conversa pelo link na bio."
- Hashtags: de 5 a 8, sempre #psicologiadastrescamadas.

## 8. Publicação (Metricool)

- blogId 7399564 · timezone America/Sao_Paulo · rede instagram · instagramData {"type":"POST"}.
- draft: true (sempre). autoPublish: true (só vale depois que o Edson tirar do rascunho).
- Horário: 09:00 do dia da postagem (terça, quinta, sábado).
- media: URLs raw do GitHub: `https://raw.githubusercontent.com/edsonpcosta/p3c-midia/main/posts/<pasta>/01.png` …
- Conferir se a primeira URL abre (HTTP 200) antes de criar o post.

## 9. Registro

- Pasta do post: `posts/AAAA-MM-DD-tema-curto/` com spec.json, legenda.txt, fontes.md e os PNGs.
- Acrescentar uma linha em `temas_usados.md`.
- Commit e push na main.
- Avisar o Edson com o tema, o link do rascunho no Metricool e a legenda.
