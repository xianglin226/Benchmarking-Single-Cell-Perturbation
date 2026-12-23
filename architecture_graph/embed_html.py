"""Refresh the data snapshot embedded in architecture_network.html from graph.json.

Run after build_graph.py:  python architecture_graph/embed_html.py

The interactive page is a self-contained widget whose inner document is HTML-escaped
inside the outer page, so the graph JSON lives there as escaped text inside
<script type="application/json" data-graph-data>. This script swaps that block for a
compact copy of graph.json (only the fields the page uses) and updates the method count
in the SVG aria-label. The page code and styling are left untouched.
"""
from pathlib import Path
import html, json, re

ROOT = Path(__file__).resolve().parent
PAGE = ROOT / 'architecture_network.html'
NODE_FIELDS = ['id', 'structure_label', 'tags', 'group', 'degree', 'x', 'y', 'lx', 'ly',
               'paper_url', 'figure_url', 'notes']
EDGE_FIELDS = ['source', 'target', 'weight', 'edge_type', 'reason']
BLOCK = re.compile(r'(&lt;script type=&quot;application/json&quot; data-graph-data&gt;)(.*?)(&lt;/script&gt;)', re.S)
COUNT = re.compile(r'(Architecture similarity network of )\d+( perturbation methods)')



def main():
    g = json.loads((ROOT / 'graph.json').read_text())
    tax = json.loads((ROOT / 'taxonomy.json').read_text())
    data = {
        'metadata': g['metadata'],
        'groups': g['groups'],
        'tagLabels': {k: v['label'] for k, v in tax['eligible_tags'].items()},
        'nodes': [{k: n[k] for k in NODE_FIELDS} for n in g['nodes']],
        'edges': [{k: e[k] for k in EDGE_FIELDS} for e in g['edges']],
    }
    payload = json.dumps(data, ensure_ascii=False, separators=(',', ':'))
    # The inner document is HTML-escaped once; '</' must never appear raw in a JSON script block.
    escaped = html.escape(payload.replace('</', '<\\/'), quote=True)
    page = PAGE.read_text(encoding='utf-8')
    if len(BLOCK.findall(page)) != 1:
        raise SystemExit('expected exactly one embedded data-graph-data block')
    page = BLOCK.sub(lambda m: m.group(1) + escaped + m.group(3), page)
    page, n = COUNT.subn(lambda m: f"{m.group(1)}{len(data['nodes'])}{m.group(2)}", page)
    PAGE.write_text(page, encoding='utf-8')
    # Round-trip check: the page must decode back to the same data.
    back = json.loads(html.unescape(BLOCK.search(page).group(2)).replace('<\\/', '</'))
    assert back == data
    print(f"embedded {len(data['nodes'])} nodes / {len(data['edges'])} edges into {PAGE.name} (aria-label updated: {n})")


if __name__ == '__main__':
    main()
