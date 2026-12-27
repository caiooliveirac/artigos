# artigos — os estudos que guiam a medicina de emergência

Instruções para qualquer agente (Claude ou outro) que trabalhe neste repositório.
Leia inteiro antes de criar ou alterar qualquer arquivo.

## O que é

Acervo pessoal do Caio (médico emergencista, preceptor de internos) para discutir,
no plantão, os estudos que definiram condutas em medicina de emergência.
Ferramenta dele, não é produto. O repositório e o site
(https://artigos.mnrs.com.br) são públicos por decisão do Caio; o acervo de PDFs
e figuras continua privado e fora daqui.

A unidade do sistema é a **decisão clínica**, não o artigo:

```
Tema  →  Decisão  →  linha do tempo de estudos  →  Ficha de cada estudo
(AVC isquêmico)  ("até quando trombolisar?")  (NINDS → ECASS III → ...)  (NINDS)
```

## Estrutura

```
CLAUDE.md                     este arquivo
temas/<tema>.md               decisões do tema, conduta atual e linha do tempo
fichas/_modelo.md             modelo de ficha (copiar, nunca editar no lugar)
fichas/<tema>/<id>.md         uma ficha por estudo (todo estudo do tema tem a sua)
scripts/build.py              gera o site a partir de temas/ e fichas/
scripts/modelo.html           página (HTML, CSS e JS) onde o build embute os dados
scripts/fontes/               as duas fontes do site (licença OFL), embutidas pelo build
scripts/icones/               ícones do aplicativo (o build copia para site/ e escreve o manifesto)
scripts/sw.js                 guarda a página para abrir sem rede
site/                         saída do build — NUNCA editar à mão
infra/worker.js               Worker do Cloudflare que serve o site
acervo/                       PDFs e recortes de figuras — NUNCA versionado (.gitignore)
```

Toda ficha tem a seção `## Resumo`: um parágrafo que conta como o estudo chegou
à conclusão (quantos pacientes, randomizados para quê, desfecho de cada grupo
com o efeito e o p, segurança). No site ele abre sob o nome do estudo. Uma ficha
só com o Resumo é uma ficha "só-resumo"; quando ganha PICO, Resultados e as
demais seções do modelo, vira ficha completa.

Quando o PubMed não traz resumo do artigo (caso do Rumack-Matthew), a ficha entra
com `leitura: pendente` e o Resumo diz isso, sem número algum, até chegar o PDF.

Um tema ainda sem estudos entra com `status: planejado` e uma lista simples das
decisões previstas; aparece na barra de temas como "em preparo". O campo `ordem`
define a posição do tema na barra, `curto` é o nome que aparece nela e `matiz`
(0 a 359, graus do círculo de cores) é a cor do tema no site.

O campo `comentarios` (opcional) liga a ficha a revisões de outros sites: The Bottom
Line, EMCrit, First10EM, REBEL EM, St Emlyn's, LITFL, EM:RAP e semelhantes. É uma
linha `Site | https://... | do que trata` por revisão. Regras: a URL vem de busca
feita na hora, nunca de memória; a nota é texto próprio, curta e sem número; e
comentário nunca é fonte de número, que continua vindo do artigo. No site aparece
como "O que outros dizem", coberto no modo discussão.

**Leitura crítica** (campos opcionais da ficha, formato no `_modelo.md`):
- `vieses`: cada falha e para que lado empurra o resultado: `favor` (exagera o
  benefício), `contra`, `nulo` (apaga a diferença) ou `incerto`. A fonte diz de onde
  veio: `artigo` (limitações lidas no texto completo), `resumo`, `desenho` (dedução)
  ou o nome do site. Número tirado de site só entra aqui, com o site como fonte.
- `contas`: eventos e total por grupo. O site calcula Fisher e o índice de
  fragilidade. Só entra contagem do artigo ou reconstruída sem ambiguidade da
  porcentagem; `perdas` é quem ficou sem o desfecho.
- `efeito`: medida e intervalo. Dois ou mais na mesma decisão viram gráfico.
- `releituras`: reanálises, metanálises, revisões e cartas que respondem ao estudo,
  achadas no PubMed. O sentido (`reforca`, `enfraquece`, `acrescenta`) é em relação à
  conclusão do estudo. Procurar os dois lados: crítica sem a resposta a ela engana.
  Todo número tem de constar do resumo do artigo citado, conferido por script.
- `lacuna`: a pergunta que o estudo deixa aberta. Todas aparecem em `#/l`.

No tema, depois da Conduta, `**Confiança:** alta|moderada|baixa. Por quê` e
`**Lacuna:** ...`. São julgamento em rascunho até o Caio validar.

O build lê os arquivos por formato. Em `temas/<tema>.md`, cada decisão é um
`## N. Pergunta`, seguido do id entre crases, de uma linha `**Conduta (...):**`
e de uma tabela de nove colunas (Estudo, Ano, Revista, Papel, Ficha, Acesso,
Avisos, DOI, PMID). Mudou o formato, mude o `scripts/build.py` junto.

Convenções: nomes de arquivo e `id` em minúsculas, sem acento, com hífen
(`mr-clean`, `avc-isquemico`). Todo o conteúdo em português.

## As duas camadas

| Camada | O que contém | Onde fica |
|---|---|---|
| **Fichas** | Texto do Caio/Claude, números, perguntas de ensino, link para o original | Neste repositório |
| **Acervo** | PDFs dos artigos e recortes das figuras originais | Pasta `acervo/`, fora do git |

Regra dura: **nenhum PDF, figura original ou trecho longo de artigo entra no git.**
A ficha descreve a figura e aponta a página do PDF; o recorte vive só no acervo.

## Regras de validação (guardrails)

1. **Todo número tem fonte.** Na tabela de resultados, a coluna `Fonte` aceita só:
   `resumo` (resumo no PubMed), `pdf p.N` (página do PDF no acervo) ou
   `calculado` (dizendo de quais números).
2. **Número de memória não entra na tabela de resultados.** Vai para a seção
   "Pendente do PDF", marcado como valor de memória, até ser conferido.
3. **`status: validado` só o Caio define.** Agente cria e edita em `rascunho`.
   Uma ficha só pode ser validada depois de conferida contra o PDF.
4. **NNT e NNH são calculados por código**, a partir da diferença absoluta de risco,
   arredondados para cima, e só para desfechos com diferença estatisticamente
   significativa. Nunca estimar de cabeça.
5. **Tipo de evidência é obrigatório**: `ecr`, `ensaio-controlado` (sem randomização), `metanalise`, `observacional`,
   `regra-de-decisao` ou `diretriz`. Quando não existe ECR sobre a decisão,
   isso é dito no tema, com o porquê.
6. **Identidade do artigo conferida**: DOI e PMID vêm do PubMed/Crossref, nunca
   digitados de memória. Errata ou retratação aparece no campo `avisos`.
7. **Texto próprio.** Resumir com as próprias palavras; no máximo uma citação
   curta por artigo. Nunca copiar parágrafos.
8. **Na dúvida, escrever `pendente`.** Campo vazio honesto vale mais que
   campo preenchido errado: estas fichas são usadas para ensinar.

## Fluxo de trabalho (checkpoints)

Um tema por vez, uma decisão por lote. Cada lote vira um pull request; o Caio
revisa e aprova antes do próximo. Agentes não trabalham em paralelo nas fichas.

1. **Lista** — propor as decisões do tema e os estudos candidatos, com DOI e PMID
   conferidos. Checkpoint: Caio corta e acrescenta.
2. **Resumo** — ficha só-resumo de cada estudo, escrita a partir do resumo do
   PubMed. Todo número do parágrafo tem de constar do resumo original; conferir
   por script, número por número, antes do push.
3. **Ficha completa** — as demais seções do modelo, ainda só com números do resumo.
4. **Ingestão** — com o PDF em `acervo/<tema>/<id>.pdf`: preencher a seção
   "Pendente do PDF", trocar fontes `resumo` por `pdf p.N`, localizar a
   figura-chave e salvar o recorte em `acervo/<tema>/<id>-fig<N>.png`.
5. **Validação** — Caio confere número por número e muda `status` para `validado`.

## Produção

O site é uma página única (`site/index.html`) com todos os dados embutidos.

- **Publicar** = rodar `python3 scripts/build.py`, commitar `site/` junto com a
  mudança e dar push em `main`. Entra no ar em até uns 7 minutos (cache do
  GitHub e da borda). Não há passo de deploy no Cloudflare.
- **Como funciona**: o Worker `artigos` (conta Cloudflare do Caio, domínio
  `artigos.mnrs.com.br`) busca `site/` do branch `main` no GitHub e entrega.
  Se o GitHub falhar, serve a última cópia boa.
- **Mudou `infra/worker.js`**: reenviar o Worker ao Cloudflare (API
  `PUT /accounts/{conta}/workers/scripts/artigos`, módulo `worker.js`).
- Antes de qualquer push, o build tem de passar. Ele para com erro se uma ficha
  estiver sem campo obrigatório ou se o tema apontar para ficha inexistente.
- O site sai com `noindex` (não aparece em buscadores). Não tem login.
- Todo conteúdo com `status: rascunho` aparece marcado como rascunho no site.

## Aparência

Regras do desenho, para qualquer mudança visual continuar parecendo o mesmo site:

- **Cor por tema.** Cada tema tem um `matiz`; todas as cores saem dele em oklch,
  com a luminosidade fixa, então o contraste é igual em qualquer tema. Não
  escolher cores soltas em hexadecimal: usar as variáveis `--acento`, `--forte`
  e `--tinge`. Claro e escuro seguem o sistema.
- **Duas fontes.** Bricolage Grotesque (estreita e pesada) só para nomes de
  estudo e títulos; Instrument Sans para todo o resto. Ficam em `scripts/fontes/`
  e o build embute as duas na página, que continua sendo um arquivo só.
- **A faixa dos anos** (cada ponto é um estudo, empilhado no ano de publicação)
  é o elemento de identidade. Ela é dado, não enfeite: sai de `temas/`.
- **Efeitos só onde mostram o que mudou**: o nome do estudo viaja da linha do
  tempo até o título da ficha, o trilho se enche com a rolagem, o resumo abre com
  altura animada. Todos somem com "reduzir movimento" ligado e todos têm
  comportamento seco nos navegadores que não os suportam.
- O cabeçalho de segurança do Worker precisa de `font-src data:` para as fontes
  embutidas carregarem; sem isso o site cai nas fontes do sistema.

## Interação

Tudo em JavaScript puro dentro de `scripts/modelo.html`, sem biblioteca e sem servidor.

- **Paleta** (`Ctrl K`, `/`, o campo do cabeçalho ou "Buscar" na doca do celular):
  uma busca só para estudo, decisão, tema e comando, com setas e Enter. Não há
  mais resultado de busca dentro da página.
- **Sequência na ficha**: a ficha sabe de onde foi aberta (uma decisão ou a pauta)
  e oferece anterior e próximo por botão, setas do teclado e arrastar o dedo.
- **Pauta**: estudos marcados com a estrela para a discussão do plantão. Fica só
  no aparelho (localStorage) e vira link (`#/p/id1,id2`) para mandar aos internos.
  Nenhum dado sai do navegador.
- **Modo discussão**: cobre Frase de plantão, Resumo, Resultados, Segurança, Perguntas
  para o interno, fragilidade e o que outros dizem, e revela uma parte por vez. Os
  vieses viram um jogo: o interno diz para que lado cada falha puxa antes de ver.
- **Voltar** (do navegador ou o link da ficha) devolve a rolagem e os resumos abertos.
- **Aparência** automática, clara ou escura, pelo botão do cabeçalho.
- **Atalhos de teclado**: a lista está no próprio site, na tecla `?`. Atalho novo
  entra lá também.
- **Aplicativo**: `site/app.webmanifest` e os ícones permitem instalar no celular.
  O Worker só entrega os caminhos listados em `ARQUIVOS`; arquivo novo em `site/`
  precisa entrar lá e o Worker precisa ser reenviado.

## Fases do projeto

- [x] Fase 1 — este arquivo e o modelo de ficha
- [ ] Fase 2 — piloto de AVC isquêmico: 38 estudos com resumo, 3 fichas completas
      (NINDS, MR CLEAN, CHANCE), tudo em rascunho; **falta a validação do Caio**
- [x] Fase 3 — site no ar: barra de temas, início com as decisões, busca por
      apelido, resumo que abre sob cada estudo, fichas, modo discussão, abre sem rede
- [ ] Fase 4 — escala por tema. No ar em rascunho, só com resumo: TEP, sepse,
      edema agudo de pulmão, IAM, dissecção aórtica, hemorragia digestiva,
      cetoacidose diabética, status epilepticus, intoxicações e trauma (129 estudos).
      Faltam PCR, via aérea e o que o Caio pedir.
      As listas desses temas foram propostas pelo agente e ainda não passaram
      pelo corte do Caio (checkpoint 1).

Fora de escopo por enquanto: chat com o PDF dentro do app, login, banco de dados.

## Rastro

Commits feitos por agente dizem isso na mensagem (ex.: "Gerado por Claude").
