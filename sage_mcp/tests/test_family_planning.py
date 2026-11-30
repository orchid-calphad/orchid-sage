"""New-family proposals and fresh/external protocol resolution, without third-party packages."""
import copy
import json
import os
from pathlib import Path
from unittest.mock import patch

from sage_mcp import fresh as F, reproduce as R, server, state
from sage_mcp.repo import SageError, find_protocol, iter_steps, load_doc, schema_errors, sha256_file
from sage_mcp.tests.helpers import CRNI, REPO, SageTestCase

BASE = 'orchid-calphad-fit@2.1.2'


class FamilyProposals(SageTestCase):
    def setUp(self):
        super().setUp()
        self.bp, source = find_protocol(BASE)
        self.doc = copy.deepcopy(source)
        self.doc.update(id='test-family', version='0.1.0-draft', status='approved')
        self.change = {'type': 'create_family', 'document': self.doc}

    def propose(self, **kw):
        return F.propose_general_change(self.change, who='agent tester', why='test family scope', base=BASE, **kw)

    def test_family_is_draft_pinned_and_does_not_edit_inputs(self):
        before = copy.deepcopy(self.doc)
        base_hash = sha256_file(self.bp)
        out = self.propose()
        saved = load_doc(out['path'])
        self.assertEqual(saved['status'], 'draft')
        self.assertIn('PROPOSED', saved['status_note'])
        self.assertEqual(schema_errors(saved), [])
        base = next(i for i in saved['inputs'] if i['id'] == 'base_protocol')['files'][-1]
        self.assertEqual(base['sha256'], base_hash)
        self.assertIn(BASE, base['role'])
        self.assertEqual(out['changelog']['who'], 'agent tester')
        self.assertEqual(out['changelog']['why'], 'test family scope')
        self.assertEqual(self.doc, before)
        self.assertEqual(sha256_file(self.bp), base_hash)
        self.assertTrue(Path(out['path']).is_relative_to(state.general_dir()))
        self.assertFalse(Path(out['path']).is_relative_to(REPO))
        self.assertTrue(R.validate(out['proposed'])['ok'])
        self.assertEqual(find_protocol(out['proposed'])[1], saved)
        self.assertIn(out['proposed'], [p['ref'] for p in R.list_protocols()['protocols']])
        digest = sha256_file(out['path'])
        with self.assertRaisesRegex(SageError, 'exists'):
            self.propose()
        self.assertEqual(sha256_file(out['path']), digest)
        self.doc['version'] = '0.2.0'
        with self.assertRaisesRegex(SageError, 'exists'):
            self.propose()

    def test_invalid_documents_and_provenance_write_nothing(self):
        for document in (None, {}, {'type': 'specific_protocol'}, {**self.doc, 'version': '../escape'},
                         {**self.doc, 'id': '../escape'}, {**self.doc, 'sections': 'invalid'}):
            with self.subTest(document=document):
                with self.assertRaises(SageError):
                    F.propose_general_change({'type': 'create_family', 'document': document}, 'agent', 'reason', base=BASE)
        for who, why in (('', 'reason'), (' ', 'reason'), ('agent', ' '), ('server', 'reason')):
            with self.assertRaises(SageError):
                F.propose_general_change(self.change, who, why, base=BASE)
        for extra in ({'id': 'wrong'}, {'version': '3.0.0'}, {'base_sha256': '0' * 64}):
            with self.assertRaises(SageError):
                F.propose_general_change({**self.change, **extra}, 'agent', 'reason', base=BASE)
        with self.assertRaises(SageError):
            self.propose(bump_kind='minor')
        with self.assertRaises(SageError):
            F.propose_general_change(self.change, 'agent', 'reason', base=CRNI)
        with self.assertRaises(SageError):
            F.propose_general_change(self.change, 'agent', 'reason', base='unknown-base')
        self.assertFalse(state.general_dir().exists())

    def test_existing_family_cannot_be_created(self):
        self.doc['id'] = BASE.split('@')[0]
        with self.assertRaisesRegex(SageError, 'exists'):
            self.propose()
        self.assertFalse(state.general_dir().exists())

    def test_repository_destination_refused_before_write(self):
        with patch.dict(os.environ, {'SAGE_MCP_STATE_DIR': str(REPO / 'protocols')}):
            with self.assertRaisesRegex(SageError, 'outside the repository'):
                self.propose()
        self.assertFalse((REPO / 'protocols/general/test-family@0.1.0-draft.json').exists())

    def test_family_without_calphad_preflight_can_be_instantiated(self):
        step = copy.deepcopy(next(s for _, s in iter_steps(self.doc) if s['id'] == 'read_established_practice'))
        step.update(id='review_family', supply=[])
        self.doc['sections'] = [{'id': 'family', 'name': 'Family decisions', 'steps': [step]}]
        out = self.propose()
        new = F.new_assessment('BI-NA', 'test-instance', str(self.tmp / 'bina'), general=out['proposed'])
        self.assertTrue(new['validation']['ok'])
        self.assertEqual(new['next']['id'], 'review_family')
        requests = {r['key'] for r in new['open_decision_requests']}
        self.assertIn('review_family', requests)
        self.assertNotIn('read_established_practice', requests)
        plan = R.plan_reproduction('test-instance@0.1.0')
        self.assertEqual(plan['items'], [])
        self.assertEqual(plan['missing_replay_bindings'], ['stage', 'environment_check', 'plan'])
        self.assertEqual(R.get_protocol(out['proposed'], 'full')['document']['status'], 'draft')


class FreshPlans(SageTestCase):
    def setUp(self):
        super().setUp()
        self.root = self.tmp / 'fresh'
        self.new = F.new_assessment('BI-NA', 'fresh-fit', str(self.root))

    def test_current_aliases_read_and_plan_without_writes(self):
        before = {str(p): sha256_file(p) for p in self.root.rglob('*') if p.is_file()}
        for ref in ('fresh-fit', 'fresh-fit@0.1.0', str(self.root), self.new['protocol']):
            with self.subTest(ref=ref):
                plan = R.plan_reproduction(ref, run_root=str(self.tmp / 'replay'))
                self.assertTrue(plan['nothing_was_run'])
                self.assertEqual(plan['protocol'], 'fresh-fit@0.1.0')
                self.assertEqual(plan['items'], [])
                self.assertTrue(plan['missing_replay_bindings'])
                self.assertEqual(R.get_protocol(ref)['summary']['id'], 'fresh-fit')
                self.assertTrue(R.get_steps(ref)['steps'])
                self.assertTrue(R.validate(ref)['ok'])
                self.assertEqual(R.get_run_cards(ref)['protocol'], 'fresh-fit@0.1.0')
                self.assertIn('counts', R.verify_inputs(ref))
                self.assertIn('no evidence bundle', R.get_evidence_manifest(ref)['error'])
                self.assertIn('no dashboard data', R.get_dashboard_data(ref)['error'])
                self.assertIsNone(R.compare_outputs(ref, str(self.tmp / 'replay'))['pass'])
        self.assertFalse((self.tmp / 'replay').exists())
        self.assertEqual(before, {str(p): sha256_file(p) for p in self.root.rglob('*') if p.is_file()})

    def test_exact_history_does_not_silently_select_current(self):
        F.modify_protocol('fresh-fit', {'type': 'binding', 'name': 'example', 'value': 'bound'}, 'agent', 'fixture')
        self.assertEqual(R.plan_reproduction('fresh-fit')['protocol'], 'fresh-fit@0.2.0')
        self.assertEqual(R.plan_reproduction('fresh-fit@0.1.0')['protocol'], 'fresh-fit@0.1.0')
        self.assertTrue(R.validate('fresh-fit@0.1.0')['ok'])
        with self.assertRaisesRegex(SageError, 'historical version'):
            F.modify_protocol('fresh-fit@0.1.0', {'type': 'binding', 'name': 'x', 'value': 1}, 'agent', 'fixture')
        with self.assertRaisesRegex(SageError, 'historical version'):
            R.run_step('fresh-fit@0.1.0', 'write_plan', str(self.root), confirm=True)
        self.assertEqual(F.current_spec(self.root)[1]['version'], '0.2.0')

    def test_unknown_ids_versions_are_clear_mcp_errors(self):
        for ref, expected in (('no-such-fit', 'unknown protocol'), ('fresh-fit@9.9.9', 'unknown version')):
            out = server.plan_reproduction(ref)
            self.assertIn(expected, out['error'])
            self.assertNotIn('internal error', out['error'])

    def test_versioned_run_uses_fresh_guards(self):
        result = R.run_step('fresh-fit@0.1.0', 'write_plan', str(self.root), confirm=True)
        self.assertTrue(result['refused'])
        self.assertFalse(result['executed'])
        with self.assertRaisesRegex(SageError, 'differs'):
            R.run_step('fresh-fit@0.1.0', 'write_plan', str(self.tmp / 'other'), confirm=True)

    def test_unregistered_external_document_keeps_its_path(self):
        _, doc = find_protocol(CRNI)
        outside = copy.deepcopy(doc)
        outside.update(id='outside-fixture', version='1.0.0')
        path = self.tmp / 'external.json'
        path.write_text(json.dumps(outside))
        out = R.plan_reproduction(str(path))
        self.assertEqual(out['protocol'], 'outside-fixture@1.0.0')
        self.assertIn(str(path), out['items'][0]['command'])
        self.assertTrue(R.get_steps(str(path))['reproduce_items'])
        self.assertIn('reproduce_item', R.get_step(str(path), 'step4'))
        dry = R.run_step(str(path), 'stage', str(self.tmp / 'replay'))
        self.assertTrue(dry['dry_run'])
        self.assertIn(str(path), dry['command'])
