import argparse, csv, json, os, glob, sys, re
from collections import Counter, defaultdict

try:
    from rdflib import Graph, RDF, RDFS, OWL, URIRef
except ImportError:
    sys.exit("Instale rdflib:  pip install rdflib")

ARTEFATOS = {
    "Infosheet":          "config/[Ii]nfosheet.csv",
    "Code Mapping":       "config/[Cc]ode*[Mm]apping*.csv",
    "Properties":         "config/[Pp]roperties.csv",
    "Prefixes":           "config/[Pp]refixes.csv",
    "Dictionary Mapping": "input/DM/*.csv",
    "Codebook":           "input/CB/*.csv",
    "Timeline":           "input/TL/*.csv",
    "Arquivo de config":  "config/config_*.ini",
    "Saida TTL":          "output/ttl/*.ttl",
}

DM_SPEC = {"Attribute","attributeOf","Column","Comment","Definition","Entity","Format",
           "inRelationTo","Label","Relation","Role","Time","Unit","Value",
           "wasDerivedFrom","wasGeneratedBy"}

FAIR = {
    "F": ["Title","Identifier","Keywords","Description"],
    "A": ["Link","Date Created","Publisher"],
    "I": ["Type","Language"],
    "R": ["License","Rights","Version","Comment"],
}

def local(uri):

    u = str(uri)
    if "#" in u: return u.rsplit("#", 1)[-1]
    return u.rstrip("/").rsplit("/", 1)[-1]

def achar(base, padrao, exigir_conteudo=True):

    r = sorted(glob.glob(os.path.join(base, padrao)))
    if exigir_conteudo:
        r = [x for x in r if os.path.getsize(x) > 0]
    return r[0] if r else None

def achar_qualquer(base, padrao):
    r = sorted(glob.glob(os.path.join(base, padrao)))
    return r[0] if r else None

def ler_csv(caminho):
    if not caminho or not os.path.exists(caminho): return []
    for enc in ("utf-8-sig","utf-8","latin-1"):
        try:
            with open(caminho, newline="", encoding=enc) as f:
                return list(csv.DictReader(f))
        except UnicodeDecodeError:
            continue
    return []

def pct(a, b):
    return round(100.0*a/b, 1) if b else 0.0

def dimensao_a(proj):
    res = {}

    achados = {}
    for nome, padrao in ARTEFATOS.items():
        com_conteudo = achar(proj, padrao) is not None
        existe = achar_qualquer(proj, padrao) is not None
        achados[nome] = "gerado" if com_conteudo else ("vazio (0 byte)" if existe else "ausente")
    n_ok = sum(1 for v in achados.values() if v == "gerado")
    res["A1_completude_estrutural"] = {
        "gerados": n_ok, "exigidos": len(ARTEFATOS),
        "indice_pct": pct(n_ok, len(ARTEFATOS)),
        "detalhe": achados,
    }

    dm_path = achar(proj, "input/DM/*.csv")
    dm = ler_csv(dm_path)
    cols = set(dm[0].keys()) if dm else set()
    fora = sorted(cols - DM_SPEC)
    res["A2_conformidade_DM"] = {
        "colunas_emitidas": len(cols),
        "conformes": len(cols & DM_SPEC),
        "fora_da_especificacao": fora,
        "indice_pct": pct(len(cols & DM_SPEC), len(cols)),
        "cobertura_do_vocabulario_pct": pct(len(cols & DM_SPEC), len(DM_SPEC)),
    }

    pref_rows = ler_csv(achar(proj, "config/[Pp]refixes.csv"))
    declarados = {r.get("prefix","").strip() for r in pref_rows if r.get("prefix")}
    cb = ler_csv(achar(proj, "input/CB/*.csv"))
    usados, ocorrencias = set(), 0
    for linhas in (dm, cb):
        for r in linhas:
            for v in r.values():
                if not v: continue
                for m in re.finditer(r"\b([A-Za-z][\w\-]*):[A-Za-z_][\w\-\.]*", str(v)):
                    usados.add(m.group(1)); ocorrencias += 1
    nao_decl = sorted(usados - declarados - {"http","https"})
    res["A3_integridade_referencial"] = {
        "prefixos_declarados": len(declarados),
        "prefixos_usados": len(usados),
        "nao_declarados": nao_decl,
        "indice_pct": pct(len(usados) - len(nao_decl), len(usados)),
    }

    info = {r.get("Attribute","").strip(): (r.get("Value") or "").strip()
            for r in ler_csv(achar(proj, "config/[Ii]nfosheet.csv"))}
    fair, tot_ok, tot = {}, 0, 0
    for p, campos in FAIR.items():
        ok = [c for c in campos if info.get(c)]
        fair[p] = {"preenchidos": len(ok), "previstos": len(campos),
                   "indice_pct": pct(len(ok), len(campos)),
                   "vazios": [c for c in campos if not info.get(c)]}
        tot_ok += len(ok); tot += len(campos)
    res["A4_aderencia_FAIR"] = {"por_principio": fair, "indice_pct": pct(tot_ok, tot)}
    return res, dm, cb

pref_rows_global = []

def dimensao_b(proj, dm, cb, onto_path, dados_path=None):
    global pref_rows_global
    pref_rows_global = ler_csv(achar(proj, "config/[Pp]refixes.csv")) or []
    res = {}
    ttl = achar(proj, "output/ttl/*.ttl")
    if not ttl:
        bruto_existe = achar_qualquer(proj, "output/ttl/*.ttl")
        if bruto_existe:
            return {"erro": "TTL existe mas esta VAZIO (0 byte) — o grafo nao foi gerado",
                    "arquivo": os.path.basename(bruto_existe),
                    "consequencia": "as metricas B0 a B4 (completude, consistencia, cobertura) nao podem ser calculadas"}, None
        return {"erro": "TTL nao encontrado"}, None

    bruto = open(ttl, "rb").read()
    try:
        bruto.decode("utf-8"); utf8_ok = True; reparo = None
    except UnicodeDecodeError as e:
        utf8_ok = False; reparo = f"byte 0x{bruto[e.start]:02x} na posicao {e.start}"
    res["B0_conformidade_serializacao"] = {
        "arquivo": os.path.basename(ttl),
        "utf8_valido": utf8_ok,
        "primeira_ocorrencia": reparo,
        "bytes_invalidos": 0 if utf8_ok else sum(
            1 for b in bruto if b >= 0x80) and len(bruto) - len(bruto.decode("utf-8","ignore").encode("utf-8")),
        "nota": "A especificacao Turtle (W3C) exige codificacao UTF-8; arquivo nao conforme falha em parsers padrao.",
    }

    g = Graph()
    if utf8_ok:
        g.parse(ttl, format="turtle")
    else:
        import tempfile
        texto = bruto.decode("latin-1")
        tmp = tempfile.NamedTemporaryFile("w", suffix=".ttl", delete=False, encoding="utf-8")
        tmp.write(texto); tmp.close()
        g.parse(tmp.name, format="turtle")
        res["B0_conformidade_serializacao"]["acao"] = "reprocessado como latin-1 para permitir a medicao"
    res["_grafo"] = {"arquivo": os.path.basename(ttl), "triplas": len(g)}

    mapeadas = {r["Column"].strip() for r in dm
                if r.get("Column") and (r.get("Attribute") or r.get("Entity"))}

    dados_path = dados_path or achar(proj, "input/Data/*.csv")
    linhas = ler_csv(dados_path)

    def norm(s):
        return re.sub(r"\s+", " ", str(s)).strip().lower()

    literais = {norm(o) for o in g.objects(None, None) if not isinstance(o, URIRef)}
    literais.discard("")

    esperadas = cobertas = celulas_vazias = 0
    faltantes = Counter()
    for row in linhas:
        for c in mapeadas:
            v = (row.get(c) or "").strip()
            if not v:
                celulas_vazias += 1
                continue
            esperadas += 1
            if norm(v) in literais:
                cobertas += 1
            else:
                faltantes[c] += 1

    res["B1_completude_grafo"] = {
        "linhas_dataset": len(linhas),
        "colunas_mapeadas_no_DM": len(mapeadas),
        "celulas_anotaveis_esperadas": esperadas,
        "celulas_representadas_no_grafo": cobertas,
        "celulas_vazias_no_dataset": celulas_vazias,
        "indice_pct": pct(cobertas, esperadas),
        "colunas_com_perda": [{"coluna": k, "celulas": v} for k, v in faltantes.most_common(10)],
        "literais_distintos_no_grafo": len(literais),
    }

    og = Graph()
    try:
        og.parse(onto_path)
    except Exception as e:
        res["_onto_erro"] = str(e)
    classes_onto = {str(s) for s in og.subjects(RDF.type, OWL.Class) if isinstance(s, URIRef)}
    props_onto = set()
    for t in (OWL.ObjectProperty, OWL.DatatypeProperty, RDF.Property, OWL.AnnotationProperty):
        props_onto |= {str(s) for s in og.subjects(RDF.type, t) if isinstance(s, URIRef)}

    from collections import Counter as _C
    def _ns(u):
        return u.rsplit("#",1)[0]+"#" if "#" in u else u.rsplit("/",1)[0]+"/"
    cnt_onto = _C(_ns(c) for c in classes_onto)
    NS_ONTO = cnt_onto.most_common(1)[0][0] if cnt_onto else ""
    NS = ""
    for r in pref_rows_global:
        if (r.get("prefix") or "").strip().lower() == "ontriscal":
            NS = (r.get("url") or "").strip()
    if not NS:
        cnt_g = _C(_ns(str(o)) for o in g.objects(None, RDF.type) if isinstance(o, URIRef))
        NS = cnt_g.most_common(1)[0][0] if cnt_g else NS_ONTO
    classes_onto_ns = {c for c in classes_onto if c.startswith(NS_ONTO)} or classes_onto
    res["B_namespaces"] = {
        "namespace_da_ontologia": NS_ONTO,
        "classes_nesse_namespace": len([c for c in classes_onto if c.startswith(NS_ONTO)]),
        "namespace_usado_pelo_grafo": NS,
        "divergem": NS_ONTO != NS,
        "nota": ("Os dois namespaces divergem. A comparacao e feita por NOME LOCAL do termo, "
                 "mas um reasoner trataria as URIs como entidades distintas: alinhar o prefixes.csv "
                 "a ontologia, ou publicar a ontologia sob o namespace usado pelo grafo."),
    }

    usadas_tipo = {str(o) for o in g.objects(None, RDF.type)
                   if isinstance(o, URIRef) and str(o).startswith(NS)}
    preds_usados = {str(p) for p in set(g.predicates(None, None))
                    if str(p).startswith(NS)}

    classes_local = {local(c) for c in classes_onto}
    orfas = sorted({c for c in usadas_tipo if local(c) not in classes_local})
    props_local = {local(p) for p in props_onto}
    preds_orfaos = sorted({p for p in preds_usados if local(p) not in props_local})
    tot_termos = len(usadas_tipo) + len(preds_usados)

    import difflib
    mapa_caixa = {c.lower(): c for c in classes_local}
    orfas_caixa, orfas_reais = [], []
    for o in orfas:
        ln = local(o)
        if ln.lower() in mapa_caixa:
            orfas_caixa.append(f"{ln} -> {mapa_caixa[ln.lower()]} (divergencia de caixa)")
            continue
        perto = difflib.get_close_matches(ln.lower(), list(mapa_caixa), n=1, cutoff=0.86)
        if perto:
            orfas_caixa.append(f"{ln} -> {mapa_caixa[perto[0]]} (grafia divergente)")
        else:
            orfas_reais.append(ln)

    res["B2_consistencia_vocabulario"] = {
        "classes_usadas_no_GC": len(usadas_tipo),
        "classes_sem_declaracao_na_ontologia": len(orfas),
        "orfas_por_grafia_divergente": sorted(orfas_caixa),
        "orfas_termo_inexistente": sorted(orfas_reais),
        "exemplos_orfaos": [local(o) for o in orfas[:12]],
        "predicados_dominio_usados": len(preds_usados),
        "predicados_sem_declaracao": len(preds_orfaos),
        "indice_pct": pct(tot_termos - len(orfas) - len(preds_orfaos), tot_termos),
        "nota": "Consistencia logica formal (satisfatibilidade) exige reasoner HermiT/Pellet no Protege.",
    }

    usadas_local = {local(c) for c in usadas_tipo}
    onto_local = {local(c) for c in classes_onto_ns}
    cobertas = usadas_local & onto_local
    res["B3_cobertura_conceitos"] = {
        "classes_dominio_na_ontologia": len(onto_local),
        "classes_instanciadas_no_GC": len(cobertas),
        "indice_pct": pct(len(cobertas), len(onto_local)),
        "nao_instanciadas_exemplos": sorted(onto_local - cobertas)[:15],
    }

    pref_dominio = {(r.get("prefix") or "").strip()
                    for r in pref_rows_global
                    if (r.get("url") or "").strip() == NS and (r.get("prefix") or "").strip()}
    declarados = set()
    campos_dm = ("Attribute", "Entity", "Role", "inRelationTo", "Relation")
    for r in dm:
        for campo in campos_dm:
            v = (r.get(campo) or "").strip()
            for pfx in pref_dominio:
                for m in re.finditer(rf'\b{re.escape(pfx)}:([A-Za-z_][\w\-\.]*)', v):
                    declarados.add(m.group(1))
    for r in cb:
        for campo in ("Class", "Code"):
            v = (r.get(campo) or "").strip()
            for pfx in pref_dominio:
                for m in re.finditer(rf'\b{re.escape(pfx)}:([A-Za-z_][\w\-\.]*)', v):
                    declarados.add(m.group(1))
    entregues = declarados & usadas_local
    res["B3b_cobertura_do_escopo_declarado"] = {
        "prefixos_de_dominio": sorted(pref_dominio),
        "conceitos_declarados_no_SDD": len(declarados),
        "conceitos_instanciados_no_GC": len(entregues),
        "indice_pct": pct(len(entregues), len(declarados)),
        "declarados_nao_instanciados": sorted(declarados - usadas_local)[:15],
        "denominador_indeterminado": len(declarados) == 0,
        "nota": ("Mede o pipeline: o que o SDD declara x o que o grafo entrega. "
                 "Quando o denominador e zero, os conceitos de dominio nao sao declarados "
                 "explicitamente nos artefatos e sao derivados pelo conversor — nesse caso a "
                 "metrica NAO se aplica e a aderencia de vocabulario (B2) e a medida valida."),
    }

    res["B4_perfil_do_grafo"] = {
        "triplas_totais": len(g),
        "sujeitos_distintos": len(set(g.subjects())),
        "predicados_distintos": len(set(g.predicates())),
        "classes_distintas_instanciadas": len(set(g.objects(None, RDF.type))),
        "prefixos_no_TTL": len(list(g.namespaces())),
    }
    return res, g

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--projeto", required=True)
    ap.add_argument("--ontologia", required=True)
    ap.add_argument("--dados")
    ap.add_argument("--json")
    a = ap.parse_args()

    A, dm, cb = dimensao_a(a.projeto)
    B, _ = dimensao_b(a.projeto, dm, cb, a.ontologia, a.dados)
    out = {"projeto": os.path.abspath(a.projeto), "dimensao_A_SDD": A, "dimensao_B_GC": B}

    print(json.dumps(out, indent=2, ensure_ascii=False))
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(out, f, indent=2, ensure_ascii=False)
        print(f"\n[ok] salvo em {a.json}", file=sys.stderr)

if __name__ == "__main__":
    main()
