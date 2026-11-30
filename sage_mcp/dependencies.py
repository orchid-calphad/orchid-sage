"""Read-only dependency projection of versioned SAGE records (standard library).

Edges point consumer -> input. No fit, file mutation, network or board posting is
performed here. Literature relationships are a separate, qualified import layer.
"""
from __future__ import annotations

import hashlib
import html
import json
import os
import re
from collections import defaultdict, deque
from pathlib import Path

from .repo import SageError, load_doc, repo_root, sha256_file, localpaths

RELATIONS = {'extends', 'instantiates', 'built_with', 'fitted_to', 'uses_unaries',
             'inherits_from', 'computed_with'}
KINDS = {'protocol', 'database', 'evidence', 'unary', 'parent_assessment', 'engine',
         'patch', 'environment', 'run_card', 'file'}
SHA = re.compile(r'^[0-9a-f]{64}$')


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True, separators=(',', ':'),
                                     ensure_ascii=False).encode()).hexdigest()


def identity(kind, name, version):
    return f'{kind}:{name}@{version}'


def evidence_membership(value):
    """Existing ids only; sorted sets, no minted ids or scientific value changes."""
    records, states = set(), set()
    def visit(x):
        if isinstance(x, dict):
            for k, v in x.items():
                vals = v if isinstance(v, list) else [v]
                if k in ('orchid_ids', 'record_ids', 'observation_id', 'id'):
                    records.update(s for s in vals if isinstance(s, str) and s.startswith('ORC-'))
                if k in ('state_ids', 'state_id', 'state_class_id'):
                    states.update(s for s in vals if isinstance(s, str) and s.startswith(('S-', 'C-')))
                visit(v)
        elif isinstance(x, list):
            for v in x:
                visit(v)
    visit(value)
    result = {'record_ids': sorted(records), 'state_ids': sorted(states)}
    result['sha256'] = digest(result)
    return result


class DependencyGraph:
    def __init__(self):
        self.nodes = {}
        self.edges = []
        self.issues = []
        self.replacements = []
        self._edge_keys = set()

    def node(self, kind, name, version, sha256=None, **meta):
        key = identity(kind, name, version)
        row = {'key': key, 'kind': kind, 'id': name, 'version': version,
               'sha256': sha256, **meta}
        if key in self.nodes:
            old = self.nodes[key]
            if old.get('sha256') and sha256 and old['sha256'] != sha256:
                raise SageError(f'conflicting content for {key}')
            # Missing references may later resolve from an authoritative document.
            for k, v in row.items():
                if v is not None and (k not in old or old[k] is None):
                    old[k] = v
        else:
            self.nodes[key] = row
        return key

    def edge(self, source, target, relation, **meta):
        if relation not in RELATIONS:
            raise SageError(f'unknown dependency relation {relation}')
        row = {'source': source, 'target': target, 'relation': relation, **meta}
        token = digest(row)
        if token not in self._edge_keys:
            self._edge_keys.add(token)
            self.edges.append(row)

    def query(self, key, downstream=False, transitive=True, layer=None):
        if key not in self.nodes:
            raise SageError(f'unknown dependency node {key}')
        adjacency = defaultdict(list)
        for edge in self.edges:
            if layer is None or edge.get('layer', 'sage') == layer:
                adjacency[edge['target' if downstream else 'source']].append(edge)
        queue, seen, found = deque([key]), {key}, {}
        while queue:
            current = queue.popleft()
            for edge in adjacency[current]:
                other = edge['source' if downstream else 'target']
                found[digest(edge)] = edge
                if other not in seen:
                    seen.add(other)
                    if transitive:
                        queue.append(other)
        keys = sorted({e['source'] for e in found.values()} | {e['target'] for e in found.values()} | {key})
        return {'root': key, 'direction': 'downstream' if downstream else 'upstream',
                'nodes': [self.nodes[k] for k in keys],
                'edges': sorted(found.values(), key=lambda x: (x['source'], x['target'], x['relation'], digest(x)))}

    def cycles(self, edges=None):
        # Iterative DFS avoids recursion limits for long inherited chains.
        adj = defaultdict(set)
        for e in self.edges if edges is None else edges:
            if e.get('requirement') != 'provenance_only':
                adj[e['source']].add(e['target'])
        colour, cycles = {}, []
        for root in sorted(self.nodes):
            if colour.get(root):
                continue
            path, positions = [root], {root: 0}
            colour[root] = 1
            stack = [(root, iter(sorted(adj[root])))]
            while stack:
                node, children = stack[-1]
                child = next(children, None)
                if child is None:
                    colour[node] = 2
                    stack.pop(); positions.pop(node); path.pop()
                elif colour.get(child) == 1:
                    cycles.append(path[positions[child]:] + [child])
                elif not colour.get(child):
                    colour[child] = 1; positions[child] = len(path); path.append(child)
                    stack.append((child, iter(sorted(adj[child]))))
        return cycles

    def closure(self, key):
        sub = self.query(key)
        keys = {n['key'] for n in sub['nodes']}
        issues = [issue for issue in self.issues if issue.get('node') in keys]
        for n in sub['nodes']:
            if not SHA.fullmatch(n.get('sha256') or ''):
                issues.append({'node': n['key'], 'reason': 'missing_sha256'})
            if n.get('availability') in ('missing', 'mismatch', 'pending'):
                issues.append({'node': n['key'], 'reason': n['availability']})
            if n['kind'] in ('protocol', 'run_card') and not n.get('protocol_type'):
                issues.append({'node': n['key'], 'reason': 'dependency_document_not_loaded'})
            if n['kind'] == 'database' and not n.get('definition_loaded'):
                issues.append({'node': n['key'], 'reason': 'database_definition_not_loaded'})
            if n.get('provisional_lineage'):
                issues.append({'node': n['key'], 'reason': 'legacy_lineage_not_declared'})
        for edge in sub['edges']:
            if edge.get('pin_status') != 'verified':
                issues.append({'edge': edge, 'reason': edge.get('pin_status', 'unverified')})
            if edge.get('requirement') != 'provenance_only' and edge.get('status') != 'resolved':
                issues.append({'edge': edge, 'reason': 'unresolved_requirement'})
        cycles = self.cycles(sub['edges'])
        return {'node': key, 'closed': not issues and not cycles, 'issues': issues,
                'cycles': cycles, 'nodes_checked': len(sub['nodes']),
                'scope': 'Recorded dependency closure, not scientific adequacy or reproduction.'}

    def impact(self, change):
        """One proposed request per lineage; an explicit event, never a promotion."""
        if not isinstance(change, dict) or not all(change.get(k) for k in ('old', 'new', 'reason')):
            raise SageError('change requires old, new {kind,id,version,sha256}, and reason')
        old = change['old']
        if old not in self.nodes:
            raise SageError(f'unknown dependency node {old}')
        new = change['new']
        if not isinstance(new, dict) or not all(new.get(k) for k in ('kind', 'id', 'version', 'sha256')):
            raise SageError('replacement requires kind, id, version and sha256')
        prior = self.nodes[old]
        if new['kind'] != prior['kind'] or new['id'] != prior['id']:
            raise SageError('replacement must retain the dependency kind and identity')
        if not SHA.fullmatch(new['sha256']):
            raise SageError('replacement sha256 must be 64 lowercase hexadecimal characters')
        new_key = identity(new['kind'], new['id'], new['version'])
        if new_key == old:
            raise SageError('replacement must have a new immutable version')
        if new_key in self.nodes and self.nodes[new_key]['sha256'] != new['sha256']:
            raise SageError('replacement conflicts with the recorded version hash')
        adj = defaultdict(list)
        for e in self.edges:
            adj[e['target']].append(e)
        paths, queue = {old: []}, deque([old])
        while queue:
            target = queue.popleft()
            for edge in sorted(adj[target], key=lambda x: (x['source'], digest(x))):
                src = edge['source']
                if src not in paths:
                    paths[src] = [edge] + paths[target]
                    queue.append(src)
        groups = defaultdict(list)
        for key in sorted(paths):
            n = self.nodes[key]
            if n['kind'] == 'database' and key != old:
                groups[n['lineage']].append({'version': n['version'], 'database': key,
                                            'causal_path': paths[key],
                                            'provisional_lineage': n.get('provisional_lineage', False)})
        requests = []
        for lineage, versions in sorted(groups.items()):
            token = digest({'lineage': lineage, 'old': old, 'new': new})[:20]
            requests.append({'id': f'REFIT-{token}', 'title': f'Refit {lineage} after upstream change',
                             'status': 'proposed', 'owner': '-', 'lineage': lineage,
                             'change': change, 'affected_versions': versions,
                             'allowed': 'Review inputs and perform a new version under its SAGE protocol; preserve prior versions.',
                             'done_test': 'New run cards, version pins and change report, or a recorded disposition.'})
        return {'change': change, 'refit_requests': requests, 'posted': False,
                'affected_nodes': sorted(paths), 'automatic_overwrites': False}

    def stale(self, changes=None):
        events = self.replacements + (changes or [])
        receipts = [self.impact(c) for c in events]
        return {'changes': receipts, 'stale_databases': sorted({v['database'] for r in receipts
                for q in r['refit_requests'] for v in q['affected_versions']}),
                'basis': 'Explicit supersedes records and supplied replacement events; no latest-version inference.'}

    def export(self):
        return {'nodes': [self.nodes[k] for k in sorted(self.nodes)],
                'edges': sorted(self.edges, key=lambda x: (x['source'], x['target'], x['relation'], digest(x))),
                'issues': self.issues, 'replacements': self.replacements,
                'direction': 'consumer -> input', 'generated': True}

    def rendered(self):
        """Self-contained, escaped HTML adjacency view; no scripts or remote assets."""
        rows = ''.join('<tr>' + ''.join('<td>' + html.escape(str(e.get(k, ''))) + '</td>'
                       for k in ('source', 'relation', 'target', 'status', 'layer')) + '</tr>'
                       for e in self.export()['edges'])
        # Compact protocol/database overview; the complete typed graph is in the table.
        selected = {k: n for k, n in self.nodes.items() if n['kind'] in ('protocol', 'database')}
        links = [e for e in self.edges if e['source'] in selected and e['target'] in selected
                 and e['relation'] in ('built_with', 'instantiates', 'extends')]
        levels = {k: 0 for k in selected}
        for _ in selected:
            updated = dict(levels)
            for e in links:
                updated[e['source']] = max(updated[e['source']], levels[e['target']] + 1)
            if updated == levels:
                break
            levels = updated
        # Bound cyclic layouts; the separate cycle report carries the defect.
        groups = defaultdict(list)
        for k in sorted(selected):
            groups[min(levels[k], 6)].append(k)
        width = max([len(v) for v in groups.values()] + [1]) * 300
        height = (max(groups, default=0) + 1) * 130 + 30
        positions = {k: (j * 300 + 10, level * 130 + 20)
                     for level, keys in groups.items() for j, k in enumerate(keys)}
        svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
               'role="img" aria-label="Protocol and database dependencies">',
               '<defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="3" '
               'orient="auto"><path d="M0,0 L0,6 L8,3 z" fill="#567"/></marker></defs>']
        for e in links:
            sx, sy = positions[e['source']]; tx, ty = positions[e['target']]
            svg.append(f'<path d="M{sx+140},{sy} L{tx+140},{ty+65}" stroke="#567" '
                       'fill="none" marker-end="url(#arrow)"/>')
        for k, (x, y) in positions.items():
            n = selected[k]
            label = n['id'] if len(n['id']) <= 37 else n['id'][:34] + '…'
            version = n['version'] if len(n['version']) <= 37 else n['version'][:34] + '…'
            svg.append(f'<g><title>{html.escape(k)}</title><rect x="{x}" y="{y}" width="280" height="65" '
                       f'rx="6" fill="{"#e6f3ed" if n["kind"] == "database" else "#edf0f8"}" stroke="#567"/>'
                       f'<text x="{x+8}" y="{y+23}" font-family="Arial" font-size="12">{html.escape(label)}</text>'
                       f'<text x="{x+8}" y="{y+45}" font-family="Arial" font-size="11">{html.escape(version)}</text></g>')
        svg.append('</svg>')
        overview = '<h2>Protocols and database versions</h2><div style="overflow:auto">' + ''.join(svg) + '</div>'
        return ('<!doctype html><meta charset="utf-8"><title>SAGE dependencies</title>'
                '<style>body{font:14px Arial;margin:2em}td,th{padding:.5em;border-bottom:1px solid #ddd;'
                'text-align:left;overflow-wrap:anywhere}table{width:100%;table-layout:fixed}</style>'
                f'<h1>SAGE dependencies</h1><p>{len(self.nodes)} nodes; {len(self.edges)} edges. '
                'Consumer → input. Unresolved source requirements remain visible.</p>' + overview +
                '<h2>All dependencies</h2><table><thead><tr><th>Consumer</th><th>Relation</th><th>Input</th><th>Status</th><th>Layer</th>'
                '</tr></thead><tbody>' + rows + '</tbody></table>')


class Builder:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.graph = DependencyGraph()
        self.docs = {}
        self.file_index = defaultdict(list)

    def resolve(self, ref, document=None):
        raw = ref.get('path', '')
        # Repository aliases must resolve to the configured worktree, not a live checkout.
        for alias in (*localpaths().REPO_ALIASES, '<orchid-sage>'):
            marker = alias + '/'
            if raw.startswith(marker):
                return self.root / raw[len(marker):]
        p = Path(raw).expanduser()
        if p.is_absolute():
            return p
        if document:
            # An externally supplied protocol may live in another worktree.
            for parent in [Path(document).parent, *Path(document).parents]:
                if (parent / 'protocols' / 'schema').is_dir() and (parent / p).is_file():
                    return parent / p
        return self.root / p

    def pin(self, ref, document=None):
        sha = ref.get('sha256')
        if not SHA.fullmatch(sha or ''):
            return 'missing_sha256'
        p = self.resolve(ref, document)
        if p.is_file():
            return 'verified' if sha256_file(p) == sha else 'mismatch'
        # Known repository content may be available as a byte-identical bundled copy.
        if sha in self.file_index:
            return 'verified'
        return 'unavailable'

    def file_node(self, ref, kind='file', name=None, document=None):
        dep = ref.get('dependency', {})
        kind = dep.get('kind', kind)
        if kind not in KINDS:
            raise SageError(f'unknown dependency kind {kind}')
        name = dep.get('id', name or ref.get('path', 'pending'))
        version = dep.get('version', 'sha256:' + (ref.get('sha256') or 'pending'))
        status = self.pin(ref, document)
        key = self.graph.node(kind, name, version, ref.get('sha256'),
                              availability={'verified': 'present', 'mismatch': 'mismatch'}.get(status, 'missing'),
                              storage_class=ref.get('storage_class'), file=ref,
                              **({'lineage': name} if kind == 'database' else {}))
        return key, status

    def link_file(self, source, ref, relation, kind='file', name=None, document=None, field=''):
        dep = ref.get('dependency', {})
        target, pin = self.file_node(ref, kind, name, document)
        self.graph.edge(source, target, dep.get('relation', relation), pin_status=pin,
                        status=dep.get('status', 'resolved'), requirement=dep.get('status', 'required'),
                        scope=dep.get('scope', ''), layer='sage', field=field)
        return target

    def build(self, paths):
        # Index local repository bytes once, without copying external inputs.
        for folder in ('protocols', 'assessments'):
            for p in sorted((self.root / folder).rglob('*')):
                if p.is_file() and '__pycache__' not in p.parts and not p.is_symlink():
                    self.file_index[sha256_file(p)].append(p)
        for path in sorted(set(map(Path, paths))):
            d = load_doc(path)
            if d.get('type') not in ('general_protocol', 'specific_protocol', 'run_card'):
                raise SageError(f'unsupported dependency document type in {path.name}')
            key = identity('run_card' if d['type'] == 'run_card' else 'protocol', d['id'], d['version'])
            sha = sha256_file(path)
            if key in self.docs and self.docs[key][2] != sha:
                raise SageError(f'conflicting content for {key}')
            self.docs[key] = (path, d, sha)
            self.file_index[sha].append(path)
            self.graph.node('run_card' if d['type'] == 'run_card' else 'protocol', d['id'], d['version'], sha,
                            protocol_type=d['type'], availability='present', status=d['status'])
        for key, (path, d, sha) in sorted(self.docs.items()):
            self.add_document(key, path, d)
        # Explicit supersession alone marks a protocol stale. Draft proposals stay prospective.
        for key, (path, d, sha) in sorted(self.docs.items()):
            if d.get('status') != 'approved':
                continue
            for ref in d.get('supersedes', []):
                if ref.get('sha256'):
                    for old, (_, od, oh) in self.docs.items():
                        if oh == ref['sha256'] and od['id'] == d['id'] and old != key:
                            self.graph.replacements.append({'old': old, 'new': {
                                'kind': 'protocol', 'id': d['id'], 'version': d['version'], 'sha256': sha},
                                'reason': ref.get('relation', 'explicit supersedes')})
        return self.graph

    def add_document(self, key, path, d):
        g = self.graph
        consumer = key
        if d['type'] == 'specific_protocol':
            a = d['artifact']; ref = a['file']
            family = (d.get('instantiates') or [{'protocol': 'unresolved'}])[0]['protocol'].split('@')[0]
            lineage = a.get('lineage', f"legacy:{d.get('system', d['id'])}/{family}/{d['id']}")
            version = a.get('version', 'sha256:' + (ref.get('sha256') or 'pending'))
            consumer = g.node('database', lineage, version, ref.get('sha256'), lineage=lineage,
                              system=d.get('system'), definition_loaded=True, provisional_lineage='lineage' not in a,
                              availability={'verified': 'present', 'mismatch': 'mismatch'}.get(self.pin(ref, path), 'pending'),
                              status=d['status'])
            g.edge(consumer, key, 'built_with', pin_status='verified', status='resolved', layer='sage', field='artifact.produced_by')
            if a.get('produced_by') != f"{d['id']}@{d['version']}":
                g.issues.append({'node': consumer, 'reason': 'artifact.produced_by differs from containing protocol'})
            for i, entry in enumerate(d.get('instantiates', [])):
                protocol = entry['protocol']; pid, ver = protocol.rsplit('@', 1)
                ref = entry['file']; expected = identity('protocol', pid, ver)
                if expected in g.nodes and g.nodes[expected]['sha256'] != ref.get('sha256'):
                    pin = 'mismatch'
                else:
                    g.node('protocol', pid, ver, ref.get('sha256'))
                    pin = self.pin(ref, path)
                g.edge(key, expected, 'instantiates', pin_status=pin, status='resolved', layer='sage', field=f'instantiates[{i}]')
            ev = d.get('evidence_selection', {}); bundle = ev.get('bundle', {})
            evref = bundle.get('states') or ev.get('manifest')
            if evref:
                ek = self.link_file(consumer, evref, 'fitted_to', 'evidence', f"{d['id']}/evidence", path, 'evidence_selection')
                ep = self.resolve(evref, path)
                membership_parts = []
                if ep.is_file() and self.pin(evref, path) == 'verified' and ep.suffix in ('.json', '.jsonl'):
                    try:
                        value = load_doc(ep) if ep.suffix == '.json' else [json.loads(s) for s in ep.read_text().splitlines()]
                        membership_parts.append(value)
                    except (ValueError, TypeError):
                        g.issues.append({'node': ek, 'reason': 'membership unavailable'})
                for i, f in enumerate(ev.get('data_files', [])):
                    self.link_file(ek, f, 'fitted_to', document=path, field=f'evidence_selection.data_files[{i}]')
                    fp = self.resolve(f, path)
                    if fp.is_file() and self.pin(f, path) == 'verified' and fp.suffix in ('.json', '.jsonl'):
                        try:
                            membership_parts.append(load_doc(fp) if fp.suffix == '.json' else
                                                    [json.loads(line) for line in fp.read_text().splitlines()])
                        except (ValueError, TypeError):
                            g.issues.append({'node': ek, 'reason': 'membership unavailable'})
                g.nodes[ek]['membership'] = evidence_membership(membership_parts)
                if not g.nodes[ek]['membership']['record_ids']:
                    g.issues.append({'node': ek, 'reason': 'observation_membership_missing'})
                if not g.nodes[ek]['membership']['state_ids']:
                    g.issues.append({'node': ek, 'reason': 'state_membership_missing'})
                for name, f in bundle.items():
                    if isinstance(f, dict) and f.get('path') and f != evref:
                        self.link_file(ek, f, 'fitted_to', 'file', document=path, field='evidence_selection.bundle.' + name)
            for i, run in enumerate(d.get('run_sequence', [])):
                if 'run_card' in run:
                    ref = run['run_card']; rp = self.resolve(ref, path)
                    matched = [rk for rk, (_, _, rh) in self.docs.items() if rh == ref.get('sha256')]
                    if matched:
                        g.edge(consumer, matched[0], 'built_with', status='resolved', pin_status=self.pin(ref, path), layer='sage', field=f'run_sequence[{i}]')
                    else:
                        self.link_file(consumer, ref, 'built_with', 'run_card', document=path, field=f'run_sequence[{i}]')
        if d['type'] == 'run_card':
            for i, ref in enumerate(d.get('inputs', [])):
                self.link_file(key, ref, 'inherits_from', document=path, field=f'inputs[{i}]')
            # executes is descriptive; do not create a back-edge to its containing recipe.
            return
        for i, inp in enumerate(d.get('inputs', [])):
            kind = inp.get('kind')
            relation, node_kind = ('uses_unaries', 'unary') if kind == 'unary_tdb' else ('inherits_from', 'file')
            for j, ref in enumerate(inp.get('files', [])):
                if d['type'] == 'general_protocol' and inp.get('id') == 'base_protocol':
                    matches = [k for k, (_, doc, h) in self.docs.items() if h == ref.get('sha256') and doc['type'] == 'general_protocol']
                    if matches:
                        g.edge(key, matches[0], 'extends', status='resolved', pin_status=self.pin(ref, path), layer='sage', field=f'inputs[{i}].files[{j}]')
                        continue
                    relation, node_kind = 'extends', 'protocol'
                self.link_file(consumer, ref, relation, node_kind, document=path, field=f'inputs[{i}].files[{j}]')
        for i, code in enumerate(d.get('code', [])):
            files = code.get('files', [])
            # Commit and metadata hash pin the declaration; closure still requires its build bytes.
            version = code.get('commit') or code.get('version') or 'sha256:' + digest(code)
            ck = g.node('engine', code.get('repository') or code['id'], version, digest({'repository': code.get('repository'), 'commit': code.get('commit'),
                        'version': version}),
                        commit=code.get('commit'), status='declaration', availability='present')
            g.edge(consumer, ck, 'computed_with', pin_status='verified' if files else 'build_bytes_unpinned',
                   status='resolved', layer='sage', field=f'code[{i}]')
            for j, ref in enumerate(files):
                self.link_file(ck, ref, 'computed_with', 'patch' if ref.get('role') == 'patch' else 'file', document=path, field=f'code[{i}].files[{j}]')
        for i, env in enumerate(d.get('environment', [])):
            if env.get('lockfile'):
                self.link_file(consumer, env['lockfile'], 'computed_with', 'environment', document=path, field=f'environment[{i}].lockfile')
            else:
                g.issues.append({'node': consumer, 'reason': f'environment[{i}] has no lockfile'})


def import_literature(graph, edges_path, papers_path=None):
    """Import qualified inheritance facts, never source quotations or PDF content.

    Evidence-row hashes are deliberately not numerical-model hashes. Literature
    queries remain separate from build inputs until a protocol explicitly binds one.
    """
    edges_path = Path(edges_path)
    rows = load_doc(edges_path)
    if not isinstance(rows, list):
        raise SageError('literature edge input must be a list')
    imported_hash = sha256_file(edges_path)
    def node(pid):
        if not isinstance(pid, str) or not pid.strip():
            raise SageError('literature parent/child identity must not be empty')
        pid = pid if not pid.startswith('10.') else 'doi:' + pid
        return graph.node('parent_assessment', pid, 'literature', None,
                          layer='literature', status='source_identity_only',
                          availability='not_verified', model_version='unresolved')
    if papers_path:
        for pid in load_doc(papers_path):
            node(pid)
    for i, row in enumerate(rows):
        src, dst = node(row.get('src') or row.get('paper_id')), node(row.get('dst') or row.get('parent_id'))
        graph.edge(src, dst, 'inherits_from', layer='literature',
                   status='resolved' if row.get('edge_satisfied') in (True, 'true') else 'unresolved',
                   requirement=row.get('requirement', 'unresolved'), pin_status='model_bytes_unpinned',
                   evidence_status=row.get('status'), source_equality=row.get('source_equality'),
                   required_version=row.get('required_version'), scope=row.get('system_scope'),
                   phase_scope=row.get('phase_scope'), parent_class=row.get('parent_class'),
                   evidence={'edge_id': row.get('edge_id'), 'row': i,
                             'row_sha256': digest(row), 'import_sha256': imported_hash,
                             'source_sha256': row.get('source_sha256')})
    return {'edges_imported': len(rows), 'import_sha256': imported_hash,
            'note': 'Evidence hashes do not assert numerical parent identity or completeness.'}


def build_graph(root=None, documents=None, literature=None, papers=None):
    root = Path(root or repo_root())
    paths = []
    for pattern in ('protocols/general/*.yaml', 'protocols/general/*.json',
                    'protocols/specific/*.yaml', 'protocols/specific/*.json', 'protocols/run_cards/*.json'):
        paths.extend(root.glob(pattern))
    paths.extend(Path(p).expanduser() for p in (documents or []))
    graph = Builder(root).build(paths)
    if literature:
        import_literature(graph, literature, papers)
    return graph


def configured_graph():
    # Operator configuration supplies external records, never a second graph ledger.
    raw = os.environ.get('SAGE_DEPENDENCY_DOCUMENTS', '[]')
    docs = json.loads(raw)
    if not isinstance(docs, list) or not all(isinstance(x, str) for x in docs):
        raise SageError('SAGE_DEPENDENCY_DOCUMENTS must be a JSON list of document paths')
    return build_graph(documents=docs, literature=os.environ.get('SAGE_DEPENDENCY_LITERATURE'),
                       papers=os.environ.get('SAGE_DEPENDENCY_PAPERS'))


def get_dependencies(node, transitive=True, layer=None):
    return configured_graph().query(node, transitive=transitive, layer=layer)


def get_dependents(node, transitive=True, layer=None):
    return configured_graph().query(node, downstream=True, transitive=transitive, layer=layer)


def check_closure(node):
    return configured_graph().closure(node)


def find_stale(changes=None):
    return configured_graph().stale(changes)


def impact_of_change(change):
    return configured_graph().impact(change)


def check_dependency_cycles():
    g = configured_graph()
    return {'cycles': g.cycles(), 'nodes': len(g.nodes), 'edges': len(g.edges)}


def export_dependencies(format='json'):
    graph = configured_graph()
    if format == 'json':
        return graph.export()
    if format == 'html':
        return {'html': graph.rendered(), 'media_type': 'text/html'}
    raise SageError('format must be json or html')
