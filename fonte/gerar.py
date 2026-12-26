"""Gera a página a partir de modelo.html e dos dados.
Uso: python3 gerar.py gravacoes-v2.json saida.html [--previa]"""
import json, pathlib, sys
dados, saida = sys.argv[1:3]
obras = json.loads(pathlib.Path(dados).read_text(encoding='utf-8'))
assert len({o['k'] for o in obras}) == len(obras), 'obra repetida'
for o in obras:
    if not o.get('g'):  # lista vazia vale como obra ainda sem gravação
        o.pop('g', None)
    ids = [g['id'] for g in o.get('g', [])]
    assert len(set(ids)) == len(ids), ('gravação repetida', o['k'])
    # A página só abre endereços https; as revistas atendem nos dois.
    for g in o.get('g', []):
        for l in g['spotify']:
            l['rotulo'] = (l.get('rotulo') or '').replace('_', ' ')
        for f in g.get('fontes', []):
            if (f.get('url') or '').startswith('http://'):
                f['url'] = 'https://' + f['url'][7:]
livro = json.loads((pathlib.Path(__file__).parent / 'citacoes-carpeaux.json').read_text(encoding='utf-8'))
livro = {c['k']: [c['citacao'], c['pagina']] for c in livro if c['citacao']}
assert livro.keys() <= {o['k'] for o in obras}, 'citação do livro sem obra'
for o in obras:
    if o['k'] in livro:
        o['l'] = livro[o['k']]
tempos = json.loads((pathlib.Path(__file__).parent / 'duracoes.json').read_text(encoding='utf-8'))
tempos = {d['k']: d for d in tempos}
assert tempos.keys() == {o['k'] for o in obras}, 'obra sem linha em duracoes.json, ou linha sem obra'
for o in obras:
    d = tempos[o['k']]
    if d['min'] or d.get('nota'):
        o['d'] = [d['min'] or 0, d.get('nota', '')]
blob = json.dumps(obras, ensure_ascii=False, separators=(',', ':')).replace('<', '\\u003c')
html = (pathlib.Path(__file__).parent / 'modelo.html').read_text(encoding='utf-8')
assert html.count('/*DADOS*/[]') == 1
html = html.replace('/*DADOS*/[]', blob)
if '--previa' in sys.argv:
    html = html.replace("const PREVIA=false", "const PREVIA=true").replace('href="icone.png?v=3"', 'href="../icone.png?v=3"').replace('url(letras/', 'url(../letras/')
pathlib.Path(saida).write_text(html, encoding='utf-8')
print(len(obras), 'obras,', sum(len(o.get('g', [])) for o in obras), 'gravações em', saida)
