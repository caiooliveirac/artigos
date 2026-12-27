---
id: apelido-em-minusculas
apelido: APELIDO
nome_completo: Nome por extenso do estudo
ano: 0000
revista: Abreviatura da revista
referencia: "Revista ano;volume:páginas"
doi: 10.xxxx/xxxxx
pmid: "00000000"
tema: id-do-tema
decisoes: [id-da-decisao]
tipo_evidencia: ecr            # ecr | ensaio-controlado (sem randomização) | metanalise | observacional | regra-de-decisao | diretriz
status: rascunho               # rascunho | validado (só o Caio muda para validado)
leitura: resumo                # resumo | integra
acesso: verificar              # pmc | revista-livre | pago | verificar
avisos: []                     # erratas, retratação, expressão de preocupação
busca: [apelido, variações, palavras que o Caio digitaria no plantão]
comentarios:                   # opcional; revisões de outros sites: Site | https://... | do que trata
  - The Bottom Line | https://www.thebottomline.org.uk/summaries/exemplo/ | Avaliação crítica do ensaio
antes: []                      # ids dos estudos que este sucede
depois: []                     # ids dos estudos que ampliaram ou contradisseram este
---

# APELIDO (ano)

## Frase de plantão

Uma frase que resume o que o estudo mudou na conduta.

## Resumo

Um parágrafo que conta como o estudo chegou à conclusão: quantos pacientes,
randomizados para quê, o desfecho de cada grupo com o efeito e o p, e a
segurança. Todo número tem de constar do resumo do artigo no PubMed (ou do PDF,
depois da ingestão). Seção obrigatória: sem ela o build para.

## PICO

- **P** — população, janela, critérios principais, n
- **I** — intervenção
- **C** — comparador
- **O** — desfecho primário

## Resultados

| Desfecho | Intervenção | Controle | Efeito | Fonte |
|---|---|---|---|---|
| Primário | | | | resumo / pdf p.N / calculado |

## Segurança

| Evento | Intervenção | Controle | Efeito | Fonte |
|---|---|---|---|---|

## Figura-chave

- **Qual**: pendente (ex.: Figura 2, distribuição do mRS aos 90 dias)
- **Página do PDF**: pendente
- **Recorte no acervo**: pendente
- **O que mostrar nela**: o que o interno deve enxergar

## Leitura crítica

Limitações e contexto, em tópicos. Opinião do Caio/Claude, não número.

## Perguntas para o interno

1. Pergunta que obriga a prever o resultado antes de ver.
2. Pergunta sobre aplicabilidade a um paciente real.
3. Pergunta sobre a limitação mais importante.

## Pendente do PDF

Itens a extrair quando o PDF estiver no acervo. Valores escritos aqui são de
memória e não valem como dado até serem conferidos.

- [ ] item
