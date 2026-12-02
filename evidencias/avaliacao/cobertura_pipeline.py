import csv, sys
from rdflib import Graph, RDF

ESTRUTURAIS = {"id_case", "document", "Source", "id_user", "User", "id_project", "Project"}
NS = "http://hadatac.org/ont/ontriscal#"

dataset, grafo = sys.argv[1], sys.argv[2]
linhas = list(csv.DictReader(open(dataset, encoding="utf-8-sig")))
colunas = [c for c in linhas[0].keys() if c not in ESTRUTURAIS]
com_valor = [c for c in colunas if any((l.get(c) or "").strip() for l in linhas)]

g = Graph()
g.parse(grafo, format="turtle")
tipos = {str(o)[len(NS):] for o in g.objects(None, RDF.type) if str(o).startswith(NS)}

viraram = [c for c in com_valor if c in tipos]
print(f"conceitos clínicos com valor no dataset: {len(com_valor)}")
print(f"viraram classe no grafo: {len(viraram)} ({100 * len(viraram) / len(com_valor):.1f}%)")
print("não viraram:", [c for c in com_valor if c not in tipos])
