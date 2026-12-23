"""Rebuild input_snapshot.json from the model tables in the root README.

Run from anywhere:  python architecture_graph/sync_snapshot.py
Then:               python architecture_graph/build_graph.py
                    python architecture_graph/embed_html.py

Every row in the four model tables of README.md (response prediction, spatial/dynamics,
target discovery, analysis/applications) becomes a graph node. Benchmarks, datasets and
scFM/README.md are out of scope. Per-model provenance already recorded in the snapshot
(note, evidence_urls, figure_source_url) is kept; new models take it from
model_figures/structures.json when available.

The script reports README models that have no entry in annotations.json; build_graph.py
refuses to run until every node is annotated.
"""
from pathlib import Path
import json, re, subprocess

ROOT = Path(__file__).resolve().parent
REPO = ROOT.parent
SECTIONS = [
    'Genetic and chemical response prediction',
    'Spatial context and cellular dynamics',
    'Target discovery and experimental design',
    'Perturbation analysis and related applications',
]
LINK = re.compile(r'^\[([^\]]+)\]\((.+)\)$')


def parse_tables(text):
    rows = []
    for sec in SECTIONS:
        start = text.index('## ' + sec)
        end = text.find('\n## ', start + 3)
        block = text[start:end if end != -1 else None]
        for line in block.splitlines():
            if not line.startswith('| [') :
                continue
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            m = LINK.match(cells[0])
            name, url = m.group(1), m.group(2)
            struct = cells[4]
            fm = LINK.match(struct)
            if fm:
                label, fig = fm.group(1), fm.group(2).split('model_figures/')[-1]
            else:
                label, fig = re.sub(r'\s*\(figure unavailable\)$', '', struct), None
            rows.append({'name': name, 'paper_url': url, 'year': int(cells[1]),
                         'venue': cells[2], 'features': cells[3], 'model_structure': label,
                         'figure_file': fig, 'section': sec})
    return rows


def main():
    text = (REPO / 'README.md').read_text(encoding='utf-8')
    rows = parse_tables(text)
    snap_path = ROOT / 'input_snapshot.json'
    old = {m['name']: m for m in json.loads(snap_path.read_text())['models']} if snap_path.exists() else {}
    structures = {m['name']: m for m in json.loads((REPO / 'model_figures/structures.json').read_text())['models']}
    models = []
    for r in rows:
        prev = old.get(r['name']) or structures.get(r['name']) or {}
        fig_changed = prev.get('figure_file') != r['figure_file']
        figure_number = None
        if r['figure_file']:
            figure_number = 2 if 'Architecture_Figure2' in r['figure_file'] else 1
        models.append({
            'name': r['name'],
            'model_structure': r['model_structure'],
            'table': 'README.md',
            'figure_file': r['figure_file'],
            'figure_number': figure_number,
            'paper_url': r['paper_url'],
            'figure_source_url': (structures.get(r['name'], {}) if fig_changed else prev).get('figure_source_url'),
            'note': prev.get('note', ''),
            'evidence_urls': prev.get('evidence_urls') or [r['paper_url']],
            'year': r['year'],
            'section': r['section'],
            'features': r['features'],
        })
    names = [m['name'] for m in models]
    dup = {n for n in names if names.count(n) > 1}
    assert not dup, f'duplicate model rows in README: {dup}'
    try:
        commit = subprocess.check_output(['git', '-C', str(REPO), 'rev-parse', 'HEAD'], text=True).strip()
    except Exception:
        commit = 'unknown'
    snap_path.write_text(json.dumps({'input_commit': commit, 'models': models}, ensure_ascii=False, indent=1))
    ann = json.loads((ROOT / 'annotations.json').read_text())
    added = sorted(set(names) - set(old))
    removed = sorted(set(old) - set(names))
    missing_ann = sorted(set(names) - set(ann))
    stale_ann = sorted(set(ann) - set(names))
    print(f'{len(models)} models written to input_snapshot.json (base commit {commit[:7]})')
    print('added:', added or '-')
    print('removed:', removed or '-')
    print('need annotations.json entries:', missing_ann or '-')
    print('annotations without README row:', stale_ann or '-')


if __name__ == '__main__':
    main()
