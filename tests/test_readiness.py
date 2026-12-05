"""Acceptance cases for A2 FR-03 and its boundary with recording a test."""
from copy import deepcopy
import json
from pathlib import Path
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

from backflow.domain import APIError, RenewalService
from backflow.http import create_server
from backflow.readiness import evaluate


class ReadinessTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / 'test.sqlite3'
        self.service = RenewalService(self.path)
        self.checklist_body = {'utility': 'Synthetic Water', 'expected_version': 0,
            'actor': 'Demo office', 'reference': 'SYN-LIST-1', 'reason': 'Synthetic fixture',
            'items': [{'id': 'identity', 'label': 'Assembly identity checked'},
                      {'id': 'access', 'label': 'Access confirmed'}]}
        self.service.create_checklist(self.checklist_body)
        draft = self.service.create_draft({'text': 'Synthetic fixture notice'})
        job, _ = self.service.approve(draft['id'], {'reviewed': True, 'reviewer': 'Demo reviewer',
            'property_name': 'Synthetic site', 'address': '10 Example Road', 'utility': 'Synthetic Water',
            'assembly_id': 'SYN-R1', 'due_date': '2026-12-31'})
        self.job = self.move(job, 'schedule', scheduled_date='2026-12-15', technician='Demo tester', gauge_id='SYN-G1')
        self.evidence = {'reviewed': True, 'checklist_version': 1, 'checked_items': ['identity', 'access'],
            'credential': {'technician': 'Demo tester', 'reference': 'SYN-CREDENTIAL', 'valid_from': '2026-01-01', 'valid_to': '2026-12-15'},
            'calibration': {'gauge_id': 'SYN-G1', 'reference': 'SYN-CALIBRATION', 'valid_from': '2026-01-01', 'valid_to': '2026-12-15'}}

    def tearDown(self):
        self.temp.cleanup()

    def move(self, job, action, **values):
        return self.service.transition(job['id'], {'version': job['version'], 'action': action,
            'actor': 'Demo operator', **values})

    def ready(self):
        return self.move(self.job, 'check_readiness', **self.evidence)

    def assert_code(self, code, callback):
        with self.assertRaises(APIError) as caught:
            callback()
        self.assertEqual(code, caught.exception.code)

    def test_missing_evidence_cannot_make_ready_or_record_test(self):
        blocked = self.move(self.job, 'check_readiness')
        self.assertEqual('Scheduled', blocked['status'])
        self.assertFalse(blocked['readiness']['ready'])
        reasons = ' '.join(blocked['readiness']['reasons'])
        self.assertIn('Tester credential', reasons)
        self.assertIn('Gauge calibration', reasons)
        self.assertIn('checklist', reasons)
        self.assert_code('INVALID_TRANSITION', lambda: self.move(blocked, 'record_test',
            tested_date='2026-12-15', result='pass', report_reference='SYN-T1'))
        self.assertEqual([], self.service.get_job(blocked['id'])['test_attempts'])

    def test_validity_before_on_after_expiry_and_before_start(self):
        checklist = self.service.list_checklists()[0]
        evidence = deepcopy(self.evidence)
        evidence['appointment'] = {k: self.job[k] for k in ('scheduled_date', 'technician', 'gauge_id')}
        for when, expected in [('2025-12-31', False), ('2026-01-01', True),
                               ('2026-12-14', True), ('2026-12-15', True), ('2026-12-16', False)]:
            with self.subTest(service_date=when):
                self.assertEqual(expected, evaluate(self.job, evidence, checklist, when)['ready'])

    def test_expired_or_missing_reference_and_unchecked_items_are_named(self):
        cases = [
            ('expired credential', lambda e: e['credential'].update(valid_to='2026-12-14'), 'Tester credential is not valid'),
            ('expired gauge', lambda e: e['calibration'].update(valid_to='2026-12-14'), 'Gauge calibration is not valid'),
            ('missing source', lambda e: e['credential'].update(reference=''), 'source/reference'),
            ('unchecked item', lambda e: e.update(checked_items=['identity']), 'Access confirmed'),
            ('wrong gauge', lambda e: e['calibration'].update(gauge_id='SYN-OTHER'), 'selected gauge'),
            ('wrong tester', lambda e: e['credential'].update(technician='Other tester'), 'selected tester'),
            ('old checklist', lambda e: e.update(checklist_version=0), 'current office checklist'),
            ('unconfirmed review', lambda e: e.update(reviewed=False), 'Confirm comparison'),
            ('reversed dates', lambda e: e['credential'].update(valid_from='2026-12-16'), 'reversed'),
        ]
        job = self.job
        for label, change, expected in cases:
            with self.subTest(case=label):
                evidence = deepcopy(self.evidence)
                change(evidence)
                job = self.move(job, 'check_readiness', **evidence)
                self.assertEqual('Scheduled', job['status'])
                self.assertIn(expected, ' '.join(job['readiness']['reasons']))
        self.assertEqual(len(cases)+1, len(job['readiness_checks']))
        self.assertTrue(all('readiness_checks' not in event['details'] for event in job['audit']))

    def test_ready_and_test_keep_evidence_after_restart(self):
        job = self.ready()
        self.assertEqual('Ready', job['status'])
        tested = self.move(job, 'record_test', tested_date='2026-12-15', result='pass', report_reference='SYN-PASS')
        reopened = RenewalService(self.path).get_job(job['id'])
        self.assertEqual(tested, reopened)
        attempt = reopened['test_attempts'][0]
        self.assertEqual('SYN-CREDENTIAL', attempt['readiness']['evidence']['credential']['reference'])
        self.assertEqual(1, attempt['readiness']['checklist_version'])
        self.assertEqual('SYN-G1', attempt['gauge_id'])
        self.assertIn('SYN-CALIBRATION', self.service.summary(job['id'])['summary_text'])
        self.assertIn('Test 2026-12-15: pass, report SYN-PASS\n  Tester: Demo tester; gauge: SYN-G1; checklist version: 1\n  Credential: SYN-CREDENTIAL',
                      self.service.summary(job['id'])['summary_text'])

    def test_actual_service_date_is_rechecked_without_partial_write(self):
        job = self.ready()
        self.assert_code('READINESS_BLOCKED', lambda: self.move(job, 'record_test',
            tested_date='2026-12-16', result='pass', report_reference='SYN-EXPIRED'))
        self.assertEqual(job, self.service.get_job(job['id']))

    def test_date_tester_and_gauge_changes_invalidate_ready(self):
        job = self.ready()
        for values in [dict(scheduled_date='2026-12-16', technician='Demo tester', gauge_id='SYN-G1'),
                       dict(scheduled_date='2026-12-15', technician='Other tester', gauge_id='SYN-G1'),
                       dict(scheduled_date='2026-12-15', technician='Demo tester', gauge_id='SYN-G2')]:
            with self.subTest(change=values):
                changed = self.move(job, 'schedule', **values)
                self.assertEqual('Scheduled', changed['status'])
                self.assertFalse(changed['readiness']['ready'])
                self.assertTrue(changed['readiness']['reasons'])
                self.assert_code('INVALID_TRANSITION', lambda: self.move(changed, 'record_test',
                    tested_date='2026-12-16', result='pass', report_reference='SYN-NOT-READY'))
                job = self.move(changed, 'schedule', scheduled_date='2026-12-15', technician='Demo tester', gauge_id='SYN-G1')
                job = self.move(job, 'check_readiness', **self.evidence)
                self.assertEqual('Ready', job['status'])

    def test_new_checklist_rechecks_pending_jobs_preserves_old_version_and_conflicts(self):
        job = self.ready()
        body = deepcopy(self.checklist_body)
        body.update(expected_version=1, reference='SYN-LIST-2', reason='Add a required office item')
        body['items'].append({'id': 'new_item', 'label': 'New office item'})
        update = self.service.create_checklist(body)
        self.assertIn(job['id'], update['rechecked_jobs'])
        current = self.service.get_job(job['id'])
        self.assertEqual('Scheduled', current['status'])
        self.assertGreater(current['version'], job['version'])
        self.assertFalse(current['readiness']['ready'])
        self.assertEqual('checklist_changed', current['audit'][-1]['action'])
        self.assert_code('VERSION_CONFLICT', lambda: self.move(job, 'record_test',
            tested_date='2026-12-15', result='pass', report_reference='SYN-STALE'))
        self.assert_code('CHECKLIST_VERSION_CONFLICT', lambda: self.service.create_checklist(body))
        versions = self.service.list_checklists()
        self.assertEqual([2, 1], [item['version'] for item in versions])
        self.assertEqual('SYN-LIST-1', versions[1]['reference'])
        incomplete = self.move(current, 'check_readiness', **{**self.evidence, 'checklist_version': 2})
        self.assertEqual('Scheduled', incomplete['status'])
        ready = self.move(incomplete, 'check_readiness', **{**self.evidence, 'checklist_version': 2,
            'checked_items': ['identity', 'access', 'new_item']})
        self.assertEqual('Ready', ready['status'])

    def test_rule_update_does_not_rewrite_completed_test_evidence(self):
        job = self.move(self.ready(), 'record_test', tested_date='2026-12-15', result='pass', report_reference='SYN-PASS')
        update = self.service.create_checklist({**self.checklist_body, 'expected_version': 1, 'reference': 'SYN-LIST-2'})
        self.assertNotIn(job['id'], update['rechecked_jobs'])
        self.assertEqual(job, self.service.get_job(job['id']))

    def test_bad_types_or_dates_leave_version_audit_and_history_unchanged(self):
        for invalid in [{'credential': []}, {'checklist_version': True}, {'checked_items': ['identity', 'identity']},
                        {'reviewed': 'yes'}, {'credential': {'valid_from': 'not-a-date'}}]:
            with self.subTest(body=invalid):
                self.assert_code('VALIDATION_ERROR', lambda: self.move(self.job, 'check_readiness', **invalid))
                self.assertEqual(self.job, self.service.get_job(self.job['id']))

    def test_missing_utility_checklist_blocks_ready(self):
        with self.service.connection() as db:
            db.execute('DELETE FROM checklists')
        job = self.ready()
        self.assertEqual('Scheduled', job['status'])
        self.assertIn('Create an office checklist', ' '.join(job['readiness']['reasons']))


class ChecklistHTTPTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        root = Path(self.temp.name)
        public = root / 'public'
        public.mkdir()
        (public / 'index.html').write_text('Demo', encoding='utf-8')
        self.service = RenewalService(root / 'test.sqlite3')
        self.server = create_server(self.service, None, public, 0)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.url = f'http://127.0.0.1:{self.server.server_port}'

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.temp.cleanup()

    def request(self, path, body=None):
        req = urllib.request.Request(self.url+path,
            data=json.dumps(body).encode() if body is not None else None,
            headers={'Content-Type': 'application/json'})
        try:
            response = urllib.request.urlopen(req)
        except urllib.error.HTTPError as error:
            response = error
        return response.status, json.loads(response.read())

    def test_checklist_api_versions_and_readiness_gate(self):
        body = {'utility': 'Demo Water', 'actor': 'Demo office', 'reference': 'SYN-LIST',
                'reason': 'Synthetic fixture', 'expected_version': 0,
                'items': [{'id': 'access', 'label': 'Confirm access'}]}
        status, data = self.request('/api/checklists', body)
        self.assertEqual(201, status)
        self.assertEqual(1, data['checklist']['version'])
        self.assertEqual(1, self.request('/api/checklists')[1]['checklists'][0]['version'])
        self.assertEqual(409, self.request('/api/checklists', body)[0])
        _, data = self.request('/api/notices/manual', {'text': 'Synthetic fixture'})
        _, data = self.request('/api/notices/'+data['draft']['id']+'/approve',
            {'reviewed': True, 'reviewer': 'Demo office', 'property_name': 'Demo', 'address': 'Example Road',
             'utility': 'Demo Water', 'assembly_id': 'SYN-HTTP', 'due_date': '2026-12-31'})
        job = data['job']
        path = '/api/jobs/'+job['id']+'/transition'
        _, data = self.request(path, {'action': 'schedule', 'actor': 'Demo office', 'version': 1,
             'scheduled_date': '2026-12-15', 'technician': 'Demo tester', 'gauge_id': 'SYN-G1'})
        job = data['job']
        status, rejected = self.request(path, {'action': 'record_test', 'actor': 'Demo tester', 'version': job['version'],
            'tested_date': '2026-12-15', 'result': 'pass', 'report_reference': 'SYN-TEST'})
        self.assertEqual(409, status)
        self.assertEqual('INVALID_TRANSITION', rejected['code'])
        status, data = self.request(path, {'action': 'check_readiness', 'actor': 'Demo office', 'version': job['version']})
        self.assertEqual(200, status)
        self.assertFalse(data['job']['readiness']['ready'])
        self.assertEqual('Scheduled', data['job']['status'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
