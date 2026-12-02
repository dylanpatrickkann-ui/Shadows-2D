import copy
import http.client
import importlib.util
import json
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import patch

spec = importlib.util.spec_from_file_location('room_server', Path(__file__).with_name('server.py'))
server = importlib.util.module_from_spec(spec); spec.loader.exec_module(server)


class EditorTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.rel = 'content/levels/sample/sample.level.json'
        self.path = self.root / self.rel; self.path.parent.mkdir(parents=True)
        self.doc = {'id': 'sample', 'format': 'shadows2d.level/1', 'title': 'Sample', 'player': {'start_room': 'room'}, 'unknown': {'keep': True}, 'rooms': [{'id': 'room', 'size': {'w': 200, 'h': 360}, 'floor': {'top': 190, 'bottom': 340}, 'spawns': {'start': {'x': 10, 'y': 220}}}]}
        self.path.write_text(json.dumps(self.doc))
        self.root_patch = patch.object(server, 'ROOT', self.root); self.root_patch.start()
        self.validation_patch = patch.object(server, 'validate_draft', return_value='OK'); self.validation_patch.start()
        self.http = server.HTTPServer(('127.0.0.1', 0), server.Handler)
        self.thread = threading.Thread(target=self.http.serve_forever, daemon=True); self.thread.start()
        self.host = f'127.0.0.1:{self.http.server_port}'

    def tearDown(self):
        self.http.shutdown(); self.http.server_close(); self.thread.join()
        self.root_patch.stop(); self.validation_patch.stop(); self.temp.cleanup()

    def request(self, path='/api/save', body=None, headers=None):
        conn = http.client.HTTPConnection(self.host)
        hdr = {'Origin': 'http://' + self.host, 'X-Editor-Token': server.TOKEN, 'Content-Type': 'application/json'}
        if headers: hdr.update(headers)
        conn.request('POST' if body is not None else 'GET', path, body=json.dumps(body) if body is not None else None, headers=hdr)
        r = conn.getresponse(); result=(r.status, json.loads(r.read())); conn.close(); return result

    def payload(self):
        return {'path': self.rel, 'revision': server.digest(self.path.read_bytes()), 'document': copy.deepcopy(self.doc)}

    def test_valid_save_preserves_unknown_fields(self):
        req=self.payload(); req['document']['rooms'][0]['hero_scale']=1.25
        status,data=self.request(body=req)
        self.assertEqual(status,200); saved=json.loads(self.path.read_text())
        self.assertEqual(saved['unknown'],{'keep': True}); self.assertEqual(saved['rooms'][0]['hero_scale'],1.25)
        self.assertEqual(data['revision'],server.digest(self.path.read_bytes()))

    def test_stale_save_does_not_overwrite(self):
        req=self.payload();self.path.write_text('{"external": true}')
        self.assertEqual(self.request(body=req)[0],409);self.assertEqual(json.loads(self.path.read_text()),{'external':True})

    def test_validation_failure_does_not_write(self):
        req=self.payload();req['document']['rooms'][0]['hero_scale']=1.5;before=self.path.read_bytes()
        with patch.object(server,'validate_draft',side_effect=ValueError('bad reference')):
            self.assertEqual(self.request(body=req)[0],400)
        self.assertEqual(before,self.path.read_bytes())

    def test_changed_during_validation_does_not_overwrite(self):
        req=self.payload();req['document']['rooms'][0]['hero_scale']=1.5
        def changed(*_):self.path.write_text('{"external": true}');return 'OK'
        with patch.object(server,'validate_draft',side_effect=changed):self.assertEqual(self.request(body=req)[0],409)
        self.assertEqual(json.loads(self.path.read_text()),{'external':True})

    def test_missing_token_rejected(self):
        self.assertEqual(self.request(body=self.payload(),headers={'X-Editor-Token':''})[0],403)

    def test_cross_origin_rejected(self):
        self.assertEqual(self.request(body=self.payload(),headers={'Origin':'https://other.example'})[0],403)

    def test_untrusted_host_rejected(self):
        self.assertEqual(self.request('/api/levels',headers={'Host':'attacker.example'})[0],403)

    def test_outside_level_path_rejected(self):
        req=self.payload();req['path']='../../outside.level.json'
        self.assertEqual(self.request(body=req)[0],400)

    def test_invalid_scales_rejected(self):
        for v in [0,-1,True,11,float('nan')]:
            req=self.payload();req['document']['rooms'][0]['hero_scale']=v
            self.assertEqual(self.request(body=req)[0],400)

    def test_invalid_room_geometry_rejected(self):
        req=self.payload();req['document']['rooms'][0]['floor']['top']=350
        self.assertEqual(self.request(body=req)[0],400)

    def test_id_change_rejected(self):
        req=self.payload();req['document']['id']='another'
        self.assertEqual(self.request(body=req)[0],400)

    def test_read_revision(self):
        status,data=self.request('/api/level?path='+self.rel)
        self.assertEqual(status,200);self.assertEqual(data['document'],self.doc)
        self.assertEqual(data['revision'],server.digest(self.path.read_bytes()))

    def test_noop_save_leaves_file_untouched(self):
        # Browsers parse 90.0 as 90; a save without edits must not rewrite the file.
        raw = '{\n "id": "sample",\n "format": "shadows2d.level/1",\n "title": "Sample",\n "player": {"start_room": "room"},\n "rooms": [{"id": "room", "size": {"w": 200.0, "h": 360}, "floor": {"top": 190, "bottom": 340}, "spawns": {"start": {"x": 10.0, "y": 220}}}]\n}'
        self.path.write_text(raw)
        req = self.payload(); req['document'] = json.loads(raw.replace('10.0', '10').replace('200.0', '200'))
        with patch.object(server, 'validate_draft', side_effect=AssertionError('no-op save must not validate or write')):
            status, data = self.request(body=req)
        self.assertEqual(status, 200); self.assertTrue(data['unchanged']); self.assertEqual(self.path.read_text(), raw)

    def test_edit_keeps_untouched_floats_key_order_and_indent(self):
        raw = json.dumps({'id': 'sample', 'format': 'shadows2d.level/1', 'title': 'Sample', 'player': {'start_room': 'room'}, 'rooms': [{'id': 'room', 'size': {'w': 200.0, 'h': 360}, 'floor': {'top': 190, 'bottom': 340}, 'spawns': {'start': {'x': 10.0, 'y': 220.5}}, 'zzz_unknown': [1.0, {'b': 2, 'a': 1}]}]}, indent=1) + '\n'
        self.path.write_text(raw)
        req = self.payload(); d = json.loads(raw)
        d['rooms'][0]['spawns']['start']['y'] = 230           # the only edit
        d['rooms'][0]['size'] = {'h': 360, 'w': 200}          # same values, browser-style ints and different key order
        d['rooms'][0]['zzz_unknown'][0] = 1
        req['document'] = d
        status, _ = self.request(body=req); self.assertEqual(status, 200)
        out = self.path.read_text()
        self.assertEqual(out, raw.replace('"y": 220.5', '"y": 230'))

    def test_reconcile_takes_real_changes(self):
        self.assertEqual(server.reconcile({'a': 2, 'b': [1, 2, 3]}, {'b': [1.0], 'a': 1.0}), {'a': 2, 'b': [1.0, 2, 3]})
        self.assertFalse(server.same({'a': 1}, {'a': 1.0}))
        self.assertIs(server.reconcile(True, 1), True)

    def test_every_repository_level_round_trips(self):
        # Simulate open (browser JSON.parse/stringify) + save on every real level file: nothing may change.
        import shutil, subprocess
        if not shutil.which('node'):
            self.skipTest('node not installed')
        repo = Path(__file__).resolve().parents[2]
        for f in sorted((repo / 'content/levels').rglob('*.level.json')):
            if f.name.startswith('_'):
                continue
            raw = f.read_bytes(); old = json.loads(raw)
            js = subprocess.run(['node', '-e', 'process.stdout.write(JSON.stringify(JSON.parse(require("fs").readFileSync(process.argv[1],"utf8"))))', str(f)], capture_output=True, text=True, check=True).stdout
            with self.subTest(level=f.name):
                self.assertTrue(server.same(server.reconcile(json.loads(js), old), old))


if __name__=='__main__':unittest.main()
