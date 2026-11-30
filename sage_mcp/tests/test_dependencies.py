"""Dependency regressions: identity, propagation, incomplete evidence and no mutation."""
import copy
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from sage_mcp.dependencies import DependencyGraph, Builder, evidence_membership, import_literature, digest
from sage_mcp.repo import SageError, schema_errors, sha256_file
from sage_mcp import server

H = 'a' * 64
J = 'b' * 64


class DependencyTests(unittest.TestCase):
    def setUp(self):
        self.g = DependencyGraph()
        g = self.g
        self.e = g.node('evidence', 'BI-NA', '1', H)
        self.p = g.node('protocol', 'fit', '1.0.0', H, protocol_type='general_protocol')
        self.b = g.node('database', 'BI-NA/fit', '1', H, lineage='BI-NA/fit', definition_loaded=True)
        self.t = g.node('database', 'BI-NA-X/fit', '1', H, lineage='BI-NA-X/fit', definition_loaded=True)
        for a, b, relation in [(self.b,self.e,'fitted_to'), (self.b,self.p,'built_with'), (self.t,self.b,'inherits_from')]:
            g.edge(a,b,relation,pin_status='verified',status='resolved')

    def change(self, node=None):
        old = node or self.e; n = self.g.nodes[old]
        return {'old':old, 'new':{'kind':n['kind'],'id':n['id'],'version':'2','sha256':J}, 'reason':'reviewed correction'}

    def test_transitive_downstream(self):
        r=self.g.query(self.e,downstream=True)
        self.assertEqual({n['key'] for n in r['nodes']},{self.e,self.b,self.t})
        self.assertEqual(len(self.g.query(self.e,downstream=True,transitive=False)['edges']),1)

    def test_and_closure_and_missing(self):
        self.assertTrue(self.g.closure(self.t)['closed'])
        self.g.nodes[self.e]['sha256']=None
        self.assertFalse(self.g.closure(self.t)['closed'])

    def test_hash_mismatch_fails_closure(self):
        self.g.edges[0]['pin_status']='mismatch'
        self.assertFalse(self.g.closure(self.t)['closed'])

    def test_cycle_and_self_cycle(self):
        self.g.edge(self.b,self.t,'inherits_from',pin_status='verified',status='resolved')
        self.assertTrue(self.g.cycles())
        self.assertFalse(self.g.closure(self.b)['closed'])
        self.g.edge(self.e,self.e,'inherits_from')
        self.assertIn([self.e,self.e],self.g.cycles())

    def test_cycle_query_terminates(self):
        self.g.edge(self.b,self.t,'inherits_from')
        self.assertEqual(len(self.g.query(self.b)['nodes']),4)

    def test_conflicting_version_rejected(self):
        with self.assertRaises(SageError): self.g.node('evidence','BI-NA','1',J)

    def test_diamond_one_request_per_lineage(self):
        self.g.edge(self.t,self.e,'fitted_to',status='resolved',pin_status='verified')
        r=self.g.impact(self.change())
        self.assertEqual(len(r['refit_requests']),2)
        self.assertFalse(r['posted']);self.assertFalse(r['automatic_overwrites'])
        self.assertEqual(r,self.g.impact(self.change()))

    def test_impact_no_mutation(self):
        before=copy.deepcopy(self.g.export())
        self.g.impact(self.change());self.g.stale([self.change()])
        self.assertEqual(before,self.g.export())

    def test_bad_replacements(self):
        for field,value in [('id','other'),('kind','patch'),('sha256','short'),('version','1')]:
            c=self.change();c['new'][field]=value
            with self.assertRaises(SageError): self.g.impact(c)
        with self.assertRaises(SageError): self.g.impact({})

    def test_newer_draft_alone_not_stale(self):
        self.g.node('protocol','fit','9.0.0',J,status='draft')
        self.assertEqual(self.g.stale()['stale_databases'],[])

    def test_stale_explicit_event(self):
        self.assertEqual(set(self.g.stale([self.change()])['stale_databases']),{self.b,self.t})

    def test_membership_order_duplicates_values(self):
        a=[{'id':'ORC-AAAAAAAAAA','state_id':'S-0123456789','value':2},{'id':'ORC-BBBBBBBBBB'}]
        self.assertEqual(evidence_membership(a),evidence_membership(a[::-1]+a))
        b=copy.deepcopy(a);b[0]['value']=3
        self.assertEqual(evidence_membership(a),evidence_membership(b))
        self.assertNotEqual(digest(a),digest(b))  # actual input bytes must also be pinned

    def test_render_escapes(self):
        self.g.nodes[self.e]['id']='<script>'
        self.g.edge(self.e,'<script>alert(1)</script>','fitted_to')
        self.assertNotIn('<script>',self.g.rendered())

    def test_schema_extension(self):
        from sage_mcp.repo import orchidproto
        v=orchidproto().SchemaValidator()
        ref={'path':'x','sha256':H,'storage_class':'local','dependency':{
            'kind':'unary','id':'SGTE','version':'5','relation':'uses_unaries'}}
        schema={'$ref':'common.schema.json#/$defs/file_ref'}
        # Use a real minimal run card so the shared ref is exercised by the native validator.
        card={'type':'run_card','schema_version':'orchid-assessment-schema@1.0.0-draft.2',
              'id':'demo','version':'1.0.0','title':'Demo','status':'complete','run_id':'demo',
              'executes':{'specific_protocol':'specific@1.0.0','general_protocol':'fit@1.0.0','step':'fit'},
              'host':'test','started':'2026-11-30','interpreter':'python3','packages':{},'command':'none',
              'seeds':{},'inputs':[ref],'outputs':[],'results':{},'recorded_by':{'tool':'test','version':'1'}}
        self.assertEqual(schema_errors(card),[])
        card['inputs'][0]['dependency']['relation']='invalid'
        self.assertTrue(schema_errors(card))

    def test_missing_unknown_nodes(self):
        with self.assertRaises(SageError): self.g.query('unknown')
        with patch('sage_mcp.dependencies.configured_graph',return_value=self.g):
            self.assertIn('error',server.get_dependencies('unknown'))

    def test_server_tools_registered(self):
        names={fn.__name__ for fn in server.TOOLS}
        self.assertTrue({'get_dependencies','get_dependents','check_closure','find_stale','impact_of_change','export_dependencies'}<=names)
        with patch('sage_mcp.dependencies.configured_graph',return_value=self.g):
            self.assertEqual(len(server.impact_of_change(self.change())['refit_requests']),2)

    def test_literature_separate_and_unknown_ids(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'edges.json'
            rows=[{'src':'no-doi:one','dst':'unresolved:a','edge_id':'E1','status':'accepted',
                   'requirement':'required_or_omission_not_excluded','edge_satisfied':'false','quote':'private text'},
                  {'src':'no-doi:two','dst':'unresolved:b','edge_id':'E2'}]
            p.write_text(json.dumps(rows));g=DependencyGraph();import_literature(g,p)
            self.assertEqual(len(g.nodes),4)
            self.assertNotIn('private text',json.dumps(g.export()))
            self.assertTrue(all(e['layer']=='literature' for e in g.edges))
            self.assertFalse(g.closure(next(iter(g.nodes)))['closed'])

    def test_long_graph_iterative(self):
        g=DependencyGraph();last=None
        for i in range(1100):
            k=g.node('file',str(i),'1',H)
            if last: g.edge(last,k,'inherits_from')
            last=k
        self.assertEqual(g.cycles(),[])

    def test_provenance_only_not_cycle(self):
        self.g.edge(self.e,self.b,'inherits_from',requirement='provenance_only')
        self.assertEqual(self.g.cycles(),[])

    def test_database_input_propagates_to_ternary(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'binary.dat';p.write_text('binary version one')
            b=Builder(td);t=b.graph.node('database','ternary/fit','1',H,lineage='ternary/fit')
            ref={'path':str(p),'sha256':sha256_file(p),'storage_class':'local','dependency':{
                'kind':'database','id':'binary/fit','version':'1','relation':'inherits_from'}}
            k=b.link_file(t,ref,'inherits_from')
            self.assertFalse(b.graph.closure(k)['closed'])  # file alone does not close the parent's recipe
            result=b.graph.impact({'old':k,'new':{'kind':'database','id':'binary/fit','version':'2','sha256':J},'reason':'new binary'})
            self.assertEqual([r['lineage'] for r in result['refit_requests']],['ternary/fit'])

    def test_unary_engine_patch_changes(self):
        for kind,relation in [('unary','uses_unaries'),('engine','computed_with'),('patch','computed_with')]:
            n=self.g.node(kind,'shared','1',H)
            self.g.edge(self.b,n,relation,pin_status='verified',status='resolved')
            self.assertEqual(len(self.g.impact(self.change(n))['refit_requests']),2)

    def test_closure_reports_document_and_environment_gaps(self):
        self.g.issues.append({'node':self.b,'reason':'environment has no lockfile'})
        self.assertFalse(self.g.closure(self.b)['closed'])
        self.g.issues.clear()
        self.g.nodes[self.p].pop('protocol_type')
        self.assertFalse(self.g.closure(self.b)['closed'])

    def test_real_file_tampering(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/'input';p.write_text('one');b=Builder(td)
            ref={'path':str(p),'sha256':sha256_file(p),'storage_class':'local'}
            self.assertEqual(b.pin(ref),'verified')
            p.write_text('two');self.assertEqual(b.pin(ref),'mismatch')

    def test_conflicting_replacement_hash(self):
        self.g.node('evidence','BI-NA','2',H)
        with self.assertRaises(SageError): self.g.impact(self.change())

    def test_repository_alias_uses_worktree(self):
        with tempfile.TemporaryDirectory() as td:
            b=Builder(td)
            self.assertEqual(b.resolve({'path':'<orchid-sage>/protocols/x'}),Path(td).resolve()/'protocols/x')


if __name__ == '__main__':
    unittest.main()
