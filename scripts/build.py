#!/usr/bin/env python3
"""Gera o site estático a partir de temas/ e fichas/.

Uso:  python3 scripts/build.py
Saída: site/index.html (página única, com os dados embutidos) e site/sw.js.
Só biblioteca padrão do Python, de propósito: qualquer agente consegue rodar.
"""
import base64
import datetime
import html
import json
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "site"


# ---------- frontmatter (subconjunto de YAML usado nas fichas) ----------

def _escalar(v):
    v = v.strip()
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"'":
        return v[1:-1]
    v = re.sub(r"\s+#.*$", "", v)
    if re.fullmatch(r"\d+", v):
        return int(v)
    return v


def ler_frontmatter(texto, origem):
    if not texto.startswith("---\n"):
        sys.exit(f"{origem}: falta o cabeçalho entre linhas '---'")
    _, cab, corpo = texto.split("---\n", 2)
    dados, chave_lista = {}, None
    for linha in cab.splitlines():
        if not linha.strip() or linha.lstrip().startswith("#"):
            continue
        item = re.match(r"^\s+-\s+(.*)$", linha)
        if item and chave_lista:
            dados[chave_lista].append(_escalar(item.group(1)))
            continue
        m = re.match(r"^([A-Za-z_][\w-]*):\s*(.*)$", linha)
        if not m:
            sys.exit(f"{origem}: linha de cabeçalho que não entendi: {linha!r}")
        chave, valor = m.group(1), m.group(2).strip()
        chave_lista = None
        lista = re.match(r"^\[(.*)\]", valor)
        if lista:
            dentro = lista.group(1).strip()
            dados[chave] = [_escalar(x) for x in dentro.split(",")] if dentro else []
        elif valor == "":
            dados[chave] = []
            chave_lista = chave
        else:
            dados[chave] = _escalar(valor)
    return dados, corpo


# ---------- markdown (subconjunto usado nas fichas) ----------

def inline(t):
    t = html.escape(t, quote=True)
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", t)
    t = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"\[([^\]]+)\]\((https://[^)\s]+)\)", r'<a href="\2" rel="noopener">\1</a>', t)
    return t


def celulas(linha):
    return [c.strip() for c in linha.strip().strip("|").split("|")]


def bloco_html(linhas):
    primeira = linhas[0]
    if primeira.startswith("|"):
        cab = celulas(linhas[0])
        corpo = [celulas(l) for l in linhas[2:]]
        th = "".join(f"<th>{inline(c)}</th>" for c in cab)
        trs = "".join(
            "<tr>" + "".join(f'<td data-rotulo="{html.escape(cab[i], quote=True)}">{inline(c)}</td>'
                             for i, c in enumerate(l)) + "</tr>"
            for l in corpo)
        return f'<div class="tabela"><table><thead><tr>{th}</tr></thead><tbody>{trs}</tbody></table></div>'
    marcador = re.compile(r"^(?:- |\d+\. )")
    if marcador.match(primeira):
        ordenada = primeira[0].isdigit()
        itens = []
        for l in linhas:
            if marcador.match(l):
                itens.append(marcador.sub("", l, count=1).strip())
            else:
                itens[-1] += " " + l.strip()
        lis = []
        for it in itens:
            pend = re.match(r"^\[( |x)\]\s+(.*)$", it)
            if pend:
                classe = "feito" if pend.group(1) == "x" else "pendente"
                lis.append(f'<li class="{classe}">{inline(pend.group(2))}</li>')
            else:
                lis.append(f"<li>{inline(it)}</li>")
        tag = "ol" if ordenada else "ul"
        return f"<{tag}>{''.join(lis)}</{tag}>"
    return f"<p>{inline(' '.join(l.strip() for l in linhas))}</p>"


def secoes_html(corpo):
    """Divide o corpo em seções '## Título' e converte cada uma em HTML."""
    secoes, atual, bloco = [], None, []

    def fecha_bloco():
        if bloco and atual is not None:
            atual["html"] += bloco_html(bloco)
        bloco.clear()

    for linha in corpo.splitlines():
        if linha.startswith("## "):
            fecha_bloco()
            atual = {"titulo": linha[3:].strip(), "html": "", "texto": ""}
            secoes.append(atual)
        elif linha.startswith("# "):
            continue
        elif not linha.strip():
            fecha_bloco()
        else:
            if atual is not None:
                atual["texto"] += linha.strip() + " "
            bloco.append(linha)
    fecha_bloco()
    for s in secoes:
        s["texto"] = s["texto"].strip()
    return secoes


# ---------- leitura do repositório ----------

def ler_comentarios(meta, caminho):
    """Campo opcional 'comentarios': uma linha 'Site | https://... | do que trata' por revisão externa."""
    saida = []
    for linha in meta.get("comentarios", []):
        partes = [p.strip() for p in str(linha).split("|")]
        if len(partes) != 3 or not all(partes) or not partes[1].startswith("https://"):
            sys.exit(f"{caminho}: comentário fora do formato 'Site | https://... | do que trata': {linha!r}")
        saida.append({"site": partes[0], "url": partes[1], "nota": partes[2]})
    return saida


DIRECOES = ("favor", "contra", "nulo", "incerto")


def _partes(linha, n, caminho, formato):
    p = [x.strip() for x in str(linha).split("|")]
    if len(p) != n or not all(p):
        sys.exit(f"{caminho}: fora do formato '{formato}': {linha!r}")
    return p


def ler_critica(meta, caminho):
    """Campos opcionais da leitura crítica: vieses, contas (tabela 2x2) e efeito (com intervalo)."""
    vieses, contas, efeito = [], [], None
    for linha in meta.get("vieses", []):
        nome, lado, texto, fonte = _partes(linha, 4, caminho, "Nome | favor|contra|nulo|incerto | texto | fonte")
        if lado not in DIRECOES:
            sys.exit(f"{caminho}: direção de viés inválida '{lado}'")
        vieses.append({"nome": nome, "lado": lado, "texto": texto, "fonte": fonte})
    for linha in meta.get("contas", []):
        r, g1, e1, n1, g2, e2, n2, perdas = _partes(linha, 8, caminho, "rótulo | grupo | eventos | n | grupo | eventos | n | perdas")
        c = {"rotulo": r, "g": [g1, g2], "e": [int(e1), int(e2)], "n": [int(n1), int(n2)],
             "perdas": None if perdas == "-" else int(perdas)}
        if any(not 0 <= e <= n for e, n in zip(c["e"], c["n"])):
            sys.exit(f"{caminho}: conta com mais eventos do que pacientes: {linha!r}")
        contas.append(c)
    if meta.get("efeito"):
        r, m, v, lo, hi = _partes(meta["efeito"], 5, caminho, "rótulo | RR | valor | mínimo | máximo")
        efeito = {"rotulo": r, "medida": m, "v": float(v), "lo": float(lo), "hi": float(hi)}
        if not 0 < efeito["lo"] <= efeito["v"] <= efeito["hi"]:
            sys.exit(f"{caminho}: efeito fora do próprio intervalo: {meta['efeito']!r}")
    return vieses, contas, efeito


SENTIDOS = ("reforca", "enfraquece", "acrescenta")


def ler_releituras(meta, caminho):
    """Campo opcional 'releituras': o que reanálises, revisões e cartas disseram do estudo."""
    saida = []
    for linha in meta.get("releituras", []):
        sentido, quem, doi, texto = _partes(linha, 4, caminho, "reforca|enfraquece|acrescenta | Autor ano, revista | DOI | texto")
        if sentido not in SENTIDOS or not doi.startswith("10."):
            sys.exit(f"{caminho}: releitura com sentido ou DOI inválido: {linha!r}")
        saida.append({"sentido": sentido, "quem": quem, "doi": doi, "texto": texto})
    return saida


def ler_fichas():
    fichas = {}
    for caminho in sorted((RAIZ / "fichas").glob("*/*.md")):
        meta, corpo = ler_frontmatter(caminho.read_text(encoding="utf-8"), caminho)
        for campo in ("id", "apelido", "ano", "tema", "tipo_evidencia", "status", "pmid"):
            if campo not in meta:
                sys.exit(f"{caminho}: falta o campo obrigatório '{campo}'")
        if meta["id"] != caminho.stem:
            sys.exit(f"{caminho}: o id '{meta['id']}' não bate com o nome do arquivo")
        if meta["status"] not in ("rascunho", "validado"):
            sys.exit(f"{caminho}: status inválido '{meta['status']}'")
        secoes = secoes_html(corpo)
        titulos = [s["titulo"] for s in secoes]
        if "Resumo" not in titulos:
            sys.exit(f"{caminho}: falta a seção '## Resumo'")
        meta["secoes"] = [{"titulo": s["titulo"], "html": s["html"]} for s in secoes]
        meta["resumo"] = next(s["html"] for s in secoes if s["titulo"] == "Resumo")
        meta["comentarios"] = ler_comentarios(meta, caminho)
        meta["vieses"], meta["contas"], meta["efeito"] = ler_critica(meta, caminho)
        meta["releituras"] = ler_releituras(meta, caminho)
        meta["lacuna"] = str(meta.get("lacuna") or "")
        # ficha completa = já tem PICO, resultados etc.; senão é só o parágrafo-resumo
        meta["completa"] = "PICO" in titulos
        # artigo antigo sem DOI no PubMed: o link vai para a página do PubMed
        doi = str(meta.get("doi") or "")
        meta["link"] = ("https://doi.org/" + doi.replace("(", "%28").replace(")", "%29").replace("<", "%3C").replace(">", "%3E")
                        if doi else f"https://pubmed.ncbi.nlm.nih.gov/{meta['pmid']}/")
        if meta["id"] in fichas:
            sys.exit(f"{caminho}: id '{meta['id']}' repetido; o id da ficha tem de ser único entre todos os temas")
        fichas[meta["id"]] = meta
    return fichas


def ler_temas(fichas):
    temas = []
    for caminho in sorted((RAIZ / "temas").glob("*.md")):
        meta, corpo = ler_frontmatter(caminho.read_text(encoding="utf-8"), caminho)
        tema = {"id": meta["id"], "titulo": meta["titulo"], "curto": meta.get("curto", meta["titulo"]),
                "status": meta.get("status", "rascunho"),
                "ordem": meta.get("ordem", 99), "decisoes": [], "planejadas": []}
        # matiz: cor do tema no site, em graus do círculo de cores (0 a 359); sem ele, o site escolhe um
        if "matiz" in meta:
            if not isinstance(meta["matiz"], int) or not 0 <= meta["matiz"] < 360:
                sys.exit(f"{caminho}: matiz tem de ser um inteiro de 0 a 359")
            tema["matiz"] = meta["matiz"]
        decisao = None
        for linha in corpo.splitlines():
            if decisao is None and linha.startswith("- "):
                tema["planejadas"].append(linha[2:].strip())
                continue
            m = re.match(r"^## \d+\. (.+)$", linha)
            if m:
                decisao = {"id": "", "pergunta": m.group(1).strip(), "conduta": "", "confianca": None, "lacuna": "", "estudos": []}
                tema["decisoes"].append(decisao)
                continue
            if linha.startswith("## "):
                decisao = None
                continue
            if decisao is None:
                continue
            m = re.match(r"^`([a-z0-9-]+)`$", linha.strip())
            if m and not decisao["id"]:
                decisao["id"] = m.group(1)
                continue
            m = re.match(r"^\*\*Conduta[^*]*\*\*\s*(.+)$", linha.strip())
            if m:
                decisao["conduta"] = m.group(1).strip()
                continue
            m = re.match(r"^\*\*Confiança:\*\*\s*(alta|moderada|baixa)\.\s*(.+)$", linha.strip())
            if m:
                decisao["confianca"] = {"nivel": m.group(1), "porque": m.group(2).strip()}
                continue
            if linha.startswith("**Confiança"):
                sys.exit(f"{caminho}: use '**Confiança:** alta|moderada|baixa. Por quê': {linha[:60]}")
            m = re.match(r"^\*\*Lacuna:\*\*\s*(.+)$", linha.strip())
            if m:
                decisao["lacuna"] = m.group(1).strip()
                continue
            if linha.startswith("|") and not linha.startswith("|---") and not linha.startswith("| Estudo"):
                c = celulas(linha)
                if len(c) != 9:
                    sys.exit(f"{caminho}: linha de estudo com {len(c)} colunas, esperava 9: {linha[:60]}")
                ficha = re.search(r"/([a-z0-9-]+)\.md\)", c[4])
                doi = re.match(r"^\[([^\]]+)\]\((https://(?:doi\.org|pubmed\.ncbi\.nlm\.nih\.gov)/[^)]+)\)$", c[7])
                if not doi:
                    sys.exit(f"{caminho}: coluna DOI fora do formato [doi](https://doi.org/...) ou [PubMed](https://pubmed...): {c[7]}")
                if not ficha:
                    sys.exit(f"{caminho}: estudo '{c[0]}' sem link para a ficha")
                ficha_id = ficha.group(1)
                if ficha_id not in fichas:
                    sys.exit(f"{caminho}: aponta para a ficha '{ficha_id}', que não existe")
                decisao["estudos"].append({
                    "apelido": c[0], "ano": int(c[1]), "revista": c[2], "papel": c[3],
                    "ficha": ficha_id, "acesso": c[5], "avisos": "" if c[6] == "—" else c[6],
                    "doi": doi.group(1), "doi_url": doi.group(2), "pmid": c[8],
                })
        for d in tema["decisoes"]:
            if not d["id"] or not d["estudos"]:
                sys.exit(f"{caminho}: decisão '{d['pergunta']}' sem id ou sem estudos")
        if tema["status"] != "planejado" and not tema["decisoes"]:
            sys.exit(f"{caminho}: tema sem decisões; se ainda está em preparo, use 'status: planejado'")
        temas.append(tema)
    temas.sort(key=lambda t: (t["ordem"], t["titulo"]))
    return temas


# Fontes embutidas na página (licença OFL, arquivos em scripts/fontes/): assim o site
# continua sendo um arquivo só e abre sem rede com a tipografia certa.
FONTES = [
    ("Bricolage Grotesque Variable", "bricolage-grotesque.woff2", "font-weight: 200 800; font-stretch: 75% 100%;"),
    ("Instrument Sans Variable", "instrument-sans.woff2", "font-weight: 400 700;"),
]


def css_fontes():
    regras = []
    for familia, arquivo, eixos in FONTES:
        dados = base64.b64encode((RAIZ / "scripts" / "fontes" / arquivo).read_bytes()).decode("ascii")
        regras.append(f'@font-face {{ font-family: "{familia}"; font-style: normal; font-display: swap; {eixos} '
                      f'src: url(data:font/woff2;base64,{dados}) format("woff2"); }}')
    return "\n".join(regras)


def main():
    fichas = ler_fichas()
    temas = ler_temas(fichas)
    dados = {
        "gerado_em": datetime.date.today().isoformat(),
        "temas": temas,
        "fichas": fichas,
    }
    embutido = json.dumps(dados, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    modelo = (RAIZ / "scripts" / "modelo.html").read_text(encoding="utf-8")
    for marcador in ("/*__DADOS__*/", "/*__FONTES__*/"):
        if modelo.count(marcador) != 1:
            sys.exit(f"scripts/modelo.html: esperava exatamente um marcador {marcador}")
    SAIDA.mkdir(exist_ok=True)
    pagina = modelo.replace("/*__FONTES__*/", css_fontes()).replace("/*__DADOS__*/", embutido)
    (SAIDA / "index.html").write_text(pagina, encoding="utf-8")
    (SAIDA / "sw.js").write_text((RAIZ / "scripts" / "sw.js").read_text(encoding="utf-8"), encoding="utf-8")
    # Para o celular instalar o site como aplicativo: manifesto e ícones.
    icones = sorted((RAIZ / "scripts" / "icones").glob("icone-*.png"))
    for icone in icones:
        (SAIDA / icone.name).write_bytes(icone.read_bytes())
    manifesto = {
        "name": "Estudos da emergência", "short_name": "Estudos", "lang": "pt-BR",
        "description": "Os estudos por trás da conduta em medicina de emergência.",
        "start_url": "/", "scope": "/", "display": "standalone",
        "background_color": "#F9FAFC", "theme_color": "#141A26",
        "icons": [{"src": "/" + i.name, "sizes": "{0}x{0}".format(i.stem.split("-")[1]), "type": "image/png",
                   "purpose": "any maskable"} for i in icones if i.stem.split("-")[1] in ("192", "512")],
    }
    (SAIDA / "app.webmanifest").write_text(json.dumps(manifesto, ensure_ascii=False, indent=1), encoding="utf-8")
    n_estudos = len({e["pmid"] for t in temas for d in t["decisoes"] for e in d["estudos"]})
    n_dec = sum(len(t["decisoes"]) for t in temas)
    tamanho = (SAIDA / "index.html").stat().st_size
    completas = sum(1 for f in fichas.values() if f["completa"])
    print(f"temas={len(temas)} decisoes={n_dec} estudos={n_estudos} fichas={len(fichas)} "
          f"(completas={completas}) index.html={tamanho} bytes")


if __name__ == "__main__":
    main()
