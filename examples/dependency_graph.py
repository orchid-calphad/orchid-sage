"""Offline graph export and replacement demonstrations from explicitly supplied records.

python -m examples.dependency_graph --output NEW_DIR --documents protocol.json card.json
Optional --literature EDGES.json --papers PAPERS.json --incoming-evidence RECORDS.jsonl
The output directory must not exist. This tool neither fits nor registers records.
"""
import argparse
import json
import os
from pathlib import Path

from sage_mcp.dependencies import build_graph, digest, evidence_membership, DependencyGraph
from sage_mcp.repo import load_doc, repo_root, schema_errors, sha256_file


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--documents',nargs='*',default=[])
    ap.add_argument('--literature');ap.add_argument('--papers')
    ap.add_argument('--incoming-evidence',type=Path)
    args=ap.parse_args()
    out=args.output;out.mkdir(parents=True,exist_ok=False)
    def write(name,value):
        (out/name).write_text(json.dumps(value,indent=2)+'\n')
    paths=[Path(p) for p in args.documents]
    g=build_graph(documents=paths,literature=args.literature,papers=args.papers)
    write('configuration.json',vars(args)|{'output':str(out),'incoming_evidence':str(args.incoming_evidence) if args.incoming_evidence else None})
    pinpaths=paths+[Path(p) for p in (args.literature,args.papers,args.incoming_evidence) if p]
    write('source-pins.json',[{'path':str(p),'sha256':sha256_file(p)} for p in pinpaths])
    write('external-schema-validation.json',[{'path':str(p),'errors':schema_errors(load_doc(p))} for p in paths])
    write('graph.json',g.export());(out/'graph.html').write_text(g.rendered())
    changes=[]
    for n in g.nodes.values():
        if n['kind']=='evidence' and n['id']=='bina-mqm-fit/evidence':
            snapshot={'system':'BI-NA','baseline_membership':n.get('membership'),
                      'status':'proposed selection; incoming records retain their readiness and uncertainty'}
            if args.incoming_evidence:
                p=args.incoming_evidence
                rows=load_doc(p) if p.suffix=='.json' else [json.loads(s) for s in p.read_text().splitlines()]
                rows=[r for r in rows if r.get('chemical_system',r.get('system'))=='BI-NA']
                snapshot['incoming_source']={'path':str(p),'sha256':sha256_file(p)}
                snapshot['incoming_membership']=evidence_membership(rows)
                snapshot['records']=rows  # local-only artifact, no source text sent anywhere
                snapshot['membership']=evidence_membership([n.get('membership',{}),rows])
                snapshot['record_count']=len(rows)
            write('new-bina-snapshot.json',snapshot)
            changes.append({'old':n['key'],'new':{'kind':n['kind'],'id':n['id'],
                'version':'demo-next-snapshot','sha256':sha256_file(out/'new-bina-snapshot.json')},
                'reason':'Proposed new evidence snapshot for review; not adopted as a fitted objective.'})
    p=repo_root()/'protocols/general/orchid-calphad-fit@2.1.2.yaml'
    doc=load_doc(p);doc['version']='2.3.0-demo';doc['status']='draft'
    doc['status_note']='Hypothetical replacement for the dependency demonstration; no approval or fit.'
    write('new-calphad-protocol.json',doc)
    changes.append({'old':'protocol:orchid-calphad-fit@2.1.2','new':{
        'kind':'protocol','id':doc['id'],'version':doc['version'],
        'sha256':sha256_file(out/'new-calphad-protocol.json')},
        'reason':'Hypothetical new general version; not an approved replacement.'})
    write('changes.json',changes)
    write('impacts.json',[g.impact(c) for c in changes]);write('staleness.json',g.stale(changes))
    selected=[n for n in g.nodes.values() if n['kind']=='database' and
              ('bina-mqm-fit' in n['id'] or 'crni-paper-fit-step4c-b' in n['id'])]
    for i,n in enumerate(selected):
        write(f'closure-{i}.json',g.closure(n['key']))
        sub=g.query(n['key']);write(f'upstream-{i}.json',sub)
        view=DependencyGraph();view.nodes={x['key']:x for x in sub['nodes']};view.edges=sub['edges']
        (out/f'upstream-{i}.html').write_text(view.rendered())
    write('selected-databases.json',selected);write('cycles.json',{'cycles':g.cycles()})
    import collections
    summary={'nodes':len(g.nodes),'edges':len(g.edges),
       'by_kind':dict(collections.Counter(n['kind'] for n in g.nodes.values())),
       'by_relation':dict(collections.Counter(e['relation'] for e in g.edges)),
       'layers':dict(collections.Counter(e.get('layer') for e in g.edges)),
       'cycles':len(g.cycles()),'selected_databases':len(selected)}
    write('summary.json',summary);print(json.dumps(summary,indent=2))


if __name__=='__main__':
    main()
