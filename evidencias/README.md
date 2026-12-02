# Evidências da avaliação

Evidências da avaliação apresentada no TCC **Sistematização da técnica SDD por meio da ferramenta Homogenise** (Renzo Faedda Panza, Engenharia de Software, UniAcademia, 2026): telas da Homogenise, um trecho do grafo gerado, consultas SPARQL com os resultados e o instrumento de avaliação. As métricas e os limiares estão na Seção 3.4 do TCC; os resultados e a discussão, na Seção 4.3.

| Pasta | Conteúdo | Seção do TCC |
| :--- | :--- | :--- |
| [`telas/`](telas/) | A Homogenise em uso, da criação do projeto à geração do grafo | 4.2 |
| [`grafo/`](grafo/) | Trecho do grafo gerado (Turtle) | 4.3 |
| [`sparql/`](sparql/) | Consultas SPARQL e os resultados | 3.4 e 4.3 |
| [`avaliacao/`](avaliacao/) | Instrumento de avaliação e os resultados | 3.4 e 4.3 |

## Projeto avaliado

- **Projeto:** `pj2303`. O grafo (`kg_pj2303.ttl`, 4.340 triplas) foi gerado pela Homogenise em 26/03/2026.
- **Dados:** sintéticos, de tratamentos extraídos de artigos científicos citados em Silva (2023); usados apenas na validação técnica do sistema.
- **Ontologia:** ONTRISCAL (324 classes), no repositório [tcc-ontologia-ontriscal](https://github.com/renzopanza/tcc-ontologia-ontriscal).

Os arquivos do projeto (dataset, documentos do SDD e grafo completo) ficam no ambiente da Homogenise usado no trabalho e não estão publicados aqui.

## telas/

Para preservar o grafo avaliado, as telas foram capturadas em 02/12/2026 numa réplica do projeto, `pj2303evidencias`, criada na Homogenise com o mesmo dataset e com o Dictionary Mapping e o Codebook idênticos aos do `pj2303` (mesmo hash MD5).

| Arquivo | O que mostra |
| :--- | :--- |
| [`01_criacao_projeto.png`](telas/01_criacao_projeto.png) | Criação do projeto: nome, descrição, URI base, dataset e linha de pesquisa |
| [`02_projeto_criado.png`](telas/02_projeto_criado.png) | Confirmação: dataset salvo, pasta do projeto criada e projeto registrado |
| [`02_estrutura_gerada.txt`](telas/02_estrutura_gerada.txt) | Pastas e arquivos criados automaticamente ao confirmar o projeto, antes de qualquer preenchimento, incluindo o `config_pj2303evidencias.ini` |
| [`03_infosheet.png`](telas/03_infosheet.png) | Infosheet com os caminhos dos demais documentos do SDD |
| [`04_dictionary_mapping.png`](telas/04_dictionary_mapping.png) | Dictionary Mapping na interface de planilha (primeiras linhas) |
| [`05_codebook.png`](telas/05_codebook.png) | Codebook |
| [`06_geracao_grafo.png`](telas/06_geracao_grafo.png) | Geração do grafo (*Run script*), que executa o `sdd2rdf.py` e grava o arquivo TTL |

> **Sobre a tela 04.** O Dictionary Mapping do `pj2303` foi elaborado antes da interface de planilha, com outra ordem de colunas (13 colunas). Ao abri-lo, a interface mostra o cabeçalho do arquivo na linha 1 e dispõe as colunas na ordem dela; a partir da 6ª coluna, os títulos da grade não correspondem ao conteúdo. O arquivo usado na geração do grafo não foi alterado.

## grafo/

[`trecho_kg_pj2303.ttl`](grafo/trecho_kg_pj2303.ttl) traz 28 triplas do grafo completo: uma anotação (`note`) e quatro atributos ligados a ela (crença central, pensamento automático, distorção cognitiva e estratégias de enfrentamento). Cada atributo:

- é tipado por uma classe da ONTRISCAL (por exemplo, `ontriscal:CoreBelief`);
- liga-se à anotação de origem (`sio:isAttributeOf`);
- traz o valor da célula do dataset (`sio:hasValue`);
- registra o instante de geração (`prov:generatedAtTime`, do PROV-O).

As triplas foram reescritas em Turtle com prefixos, para leitura; valores e instantes estão como no arquivo.

## sparql/

Cada consulta (`.rq`) vem com o resultado (`.csv`) obtido sobre o grafo do `pj2303`.

| Consulta | Pergunta | Resultado |
| :--- | :--- | :--- |
| [`01_instancias_por_classe`](sparql/01_instancias_por_classe.rq) | Quais classes da ONTRISCAL o grafo usa, e quantos nós cada uma tem? | 47 classes |
| [`02_classes_nao_declaradas`](sparql/02_classes_nao_declaradas.rq) | Quais dessas classes não estão declaradas na ontologia? | 18: as 10 estruturais e os 8 termos discutidos na Seção 4.3 |
| [`03_proveniencia`](sparql/03_proveniencia.rq) | Quantos nós têm o instante de geração registrado? | 368 nós, gerados entre 21:33:18 e 21:36:19 (UTC) de 26/03/2026 |
| [`04_exemplo_crencas_centrais`](sparql/04_exemplo_crencas_centrais.rq) | Quais crenças centrais estão registradas, e em qual anotação? | 7 registros |

Das consultas 01 e 02 saem os números da Seção 4.3: das 47 classes usadas, 18 não estão declaradas e 29 estão (consistência bruta de 29/47 = 61,7%); sem as 10 estruturais, a consistência adotada é de 29/37 = 78,4%, e a cobertura da ONTRISCAL, de 29/324 = 9,0%.

A consulta 02 compara nomes locais, porque o grafo usa o namespace `http://hadatac.org/ont/ontriscal#`, e a ontologia, `http://ontriscal#`. Ela roda sobre a união do grafo com a ontologia; as demais, só sobre o grafo.

Ao ler as contagens, note que o `sdd2rdf.py` cria um único nó para valores idênticos, ligado a cada anotação em que o valor aparece, e registra as células vazias do dataset como um nó de valor `"nan"`. Por isso há 6 nós de `CoreBelief` (um deles `"nan"`) e 7 registros na consulta 04, que filtra o `"nan"`: uma mesma frase aparece em três anotações. Isso não altera as métricas, pois nenhuma classe tem só nós `"nan"`, e a completude considera apenas as células preenchidas.

## avaliacao/

| Arquivo | Conteúdo |
| :--- | :--- |
| [`avaliacao_gc.py`](avaliacao/avaliacao_gc.py) | Instrumento de avaliação (Python e RDFLib): conformidade estrutural do SDD; completude, consistência e cobertura do grafo |
| [`resultado_pj2303.json`](avaliacao/resultado_pj2303.json) | Resultado sobre o projeto avaliado |
| [`resultado_pj2303evidencias.json`](avaliacao/resultado_pj2303evidencias.json) | Resultado sobre a réplica usada nas telas |
| [`cobertura_pipeline.py`](avaliacao/cobertura_pipeline.py) | Segundo critério de cobertura: quais conceitos clínicos do recorte viraram classe no grafo |

| Métrica | Resultado | Limiar |
| :--- | :--- | :--- |
| Conformidade estrutural do SDD | 100%: 9/9 artefatos, 13/13 colunas e todos os prefixos usados declarados | — |
| Completude do grafo | 99,8% (403/404 células) | ≥ 95% |
| Consistência ontológica | 78,4% (29/37), valor adotado; 61,7% (29/47) bruto; 83,8% (31/37) com a grafia normalizada | ≥ 95% |
| Cobertura da ONTRISCAL | 9,0% (29/324 classes), que caracteriza o recorte | não se aplica |
| Cobertura do pipeline | 97,4% (37/38 conceitos); o que não virou classe foi `Acceptance` | ≥ 95% |

O instrumento também mede o preenchimento dos metadados FAIR do Infosheet, que é de 0% no projeto avaliado, porque esses campos não foram preenchidos; o TCC trata disso como limitação (Seção 5.2).

**Reprodutibilidade.** Desconsiderados os instantes de geração e os identificadores que mudam a cada execução, o grafo da réplica é isomorfo ao original (3.021 triplas de conteúdo em cada um), e o instrumento obteve as mesmas métricas nos dois. Os totais de triplas diferem (4.340 e 4.319) apenas nos instantes de geração: um nó reaproveitado em várias linhas recebe um instante a cada vez que é gerado, e a execução original levou mais tempo (182 instantes distintos, contra 50).

## Como reproduzir

Requisitos: Python 3 e RDFLib (`pip install rdflib`). Nos comandos, `<homogenise>` é a pasta da Homogenise que contém o projeto.

1. **Grafo:** gere o grafo na Homogenise, seguindo as telas 01 a 06, ou use o `kg_pj2303.ttl` do projeto.
2. **Ontologia:** os scripts leem a ONTRISCAL em RDF/XML. O arquivo do repositório `tcc-ontologia-ontriscal` está em OWL/XML, com as mesmas 324 classes; no Protégé, *File › Save as… › RDF/XML Syntax* faz a conversão (aqui chamada de `ontriscal.owl`).
3. **Avaliação**, a partir desta pasta:

   ```bash
   python3 avaliacao/avaliacao_gc.py --projeto <homogenise>/pj2303 --ontologia ontriscal.owl --json resultado.json
   python3 avaliacao/cobertura_pipeline.py <homogenise>/pj2303/input/Data/emrMentalHealthData.csv <homogenise>/pj2303/output/ttl/kg_pj2303.ttl
   ```

4. **Consultas:** qualquer motor SPARQL 1.1. Com o RDFLib:

   ```python
   from rdflib import Graph
   g = Graph().parse("<homogenise>/pj2303/output/ttl/kg_pj2303.ttl", format="turtle")
   # só para a consulta 02, que roda sobre a união com a ontologia:
   # g.parse("ontriscal.owl", format="xml")
   for linha in g.query(open("sparql/01_instancias_por_classe.rq", encoding="utf-8").read()):
       print(linha)
   ```

## Referência

SILVA, Evaldo O. **Homogenise**: método para modelagem ontológica do conhecimento em pesquisas quali-quanti. 162 f. Tese (Doutorado em Ciência da Informação) – Pós-Graduação em Gestão e Organização do Conhecimento, Universidade Federal de Minas Gerais, Belo Horizonte, 2023.
