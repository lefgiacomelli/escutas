"""Gera a página a partir de modelo.html e dos dados.
Uso: python3 gerar.py gravacoes-v2.json saida.html [--previa]"""
import json, pathlib, sys
dados, saida = sys.argv[1:3]
obras = json.loads(pathlib.Path(dados).read_text(encoding='utf-8'))
assert len({o['k'] for o in obras}) == len(obras), 'obra repetida'
for o in obras:
    ids = [g['id'] for g in o.get('g', [])]
    assert len(set(ids)) == len(ids), ('gravação repetida', o['k'])
blob = json.dumps(obras, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
html = (pathlib.Path(__file__).parent / 'modelo.html').read_text(encoding='utf-8')
assert html.count('/*DADOS*/[]') == 1
html = html.replace('/*DADOS*/[]', blob)
if '--previa' in sys.argv:
    html = html.replace("const PREVIA=false", "const PREVIA=true").replace('href="icone.png?v=2"', 'href="../icone.png?v=2"').replace('url(letras/', 'url(../letras/')
pathlib.Path(saida).write_text(html, encoding='utf-8')
print(len(obras), 'obras,', sum(len(o.get('g', [])) for o in obras), 'gravações em', saida)
