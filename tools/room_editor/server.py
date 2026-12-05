#!/usr/bin/env python3
"""Desktop room editor. Run: python tools/room_editor/server.py [--port 8765]."""
import argparse
import hashlib
import json
import math
import os
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, unquote

ROOT = Path(__file__).resolve().parents[2]
UI = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'tools'))
TOKEN = secrets.token_urlsafe(32)
MAX_BODY = 8 * 1024 * 1024


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def level_path(rel):
    p = (ROOT / rel).resolve()
    if not p.is_relative_to((ROOT / 'content/levels').resolve()) or not p.name.endswith('.level.json') or not p.is_file():
        raise ValueError('Choose an existing level JSON inside content/levels.')
    return p


def reconcile(new, old):
    """Carry the on-disk representation into an edited document wherever the data did not change.

    Browsers parse 90.0 as 90 and may reorder keys, so a naive save rewrites values nobody edited. Here a value that is
    numerically equal to the one on disk keeps the disk type (90.0 stays 90.0), existing keys keep their order and new
    keys go after them. Lists are matched by index; anything that really changed is taken from the edit.
    """
    if isinstance(new, dict) and isinstance(old, dict):
        out = {k: reconcile(new[k], old[k]) for k in old if k in new}
        out.update({k: v for k, v in new.items() if k not in old})
        return out
    if isinstance(new, list) and isinstance(old, list):
        return [reconcile(n, old[i]) if i < len(old) else n for i, n in enumerate(new)]
    if (isinstance(new, (int, float)) and isinstance(old, (int, float)) and not isinstance(new, bool)
            and not isinstance(old, bool) and new == old):
        return old
    return new


def same(a, b):
    """Deep equality that also compares types and key order (so 1 != 1.0 and reordered keys count as a change)."""
    if type(a) is not type(b):
        return False
    if isinstance(a, dict):
        return list(a) == list(b) and all(same(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(same(x, y) for x, y in zip(a, b))
    return a == b


def file_style(raw):
    """Indent width, ASCII escaping and trailing newline used by an existing JSON file."""
    text = raw.decode('utf-8')
    indent = None
    for line in text.splitlines()[1:]:
        stripped = line.lstrip(' ')
        if stripped and len(stripped) != len(line):
            indent = len(line) - len(stripped)
            break
    if indent is None and '\n' not in text.strip():
        indent = None  # compact single-line file
    elif indent is None:
        indent = 2
    ascii_only = all(ord(c) < 128 for c in text) and '\\u' in text
    return {'indent': indent, 'ensure_ascii': ascii_only, 'newline': text.endswith('\n')}


def serialize(doc, style):
    out = json.dumps(doc, indent=style['indent'], ensure_ascii=style['ensure_ascii'],
                     separators=None if style['indent'] is not None else (',', ':'))
    return (out + ('\n' if style['newline'] else '')).encode('utf-8')


def check_document(doc, previous):
    if not isinstance(doc, dict) or doc.get('id') != previous.get('id'):
        raise ValueError('The level id must stay unchanged.')
    if not isinstance(doc.get('rooms'), list) or not doc['rooms']:
        raise ValueError('A level needs rooms.')
    ids = [r.get('id') for r in doc['rooms']]
    if any(not isinstance(i, str) or not i for i in ids) or len(set(ids)) != len(ids):
        raise ValueError('Room ids must be nonempty and unique.')
    if doc.get('player', {}).get('start_room') not in ids:
        raise ValueError('Player start_room must exist.')
    def numbers(v):
        if isinstance(v, float) and not math.isfinite(v):
            raise ValueError('Numbers must be finite.')
        if isinstance(v, dict):
            for k, x in v.items():
                if k in ('scale', 'hero_scale') and (isinstance(x, bool) or not isinstance(x, (int, float)) or not 0.05 <= x <= 10):
                    raise ValueError('Visual scale must be between 0.05 and 10.')
                numbers(x)
        if isinstance(v, list):
            for x in v:
                numbers(x)
    numbers(doc)
    for room in doc['rooms']:
        size = room.get('size', {})
        if any(not isinstance(size.get(k), (int, float)) or size[k] <= 0 for k in ('w', 'h')):
            raise ValueError('Room width and height must be positive.')
        floor = room.get('floor', {})
        if floor.get('top', 190) >= floor.get('bottom', 340):
            raise ValueError('Floor top must be above floor bottom.')


def validate_draft(rel, doc):
    # Validate an isolated content copy, never temporarily replace the user's source.
    with tempfile.TemporaryDirectory(prefix='shadows-editor-check-') as td:
        stage = Path(td)
        shutil.copytree(ROOT / 'content', stage / 'content')
        for name in ('art', 'design', 'build'):
            if (ROOT / name).exists():
                (stage / name).symlink_to(ROOT / name, target_is_directory=True)
        (stage / rel).write_text(json.dumps(doc, ensure_ascii=False), encoding='utf-8')
        code = 'import sys;sys.path.insert(0,sys.argv[1]);import validate;from pathlib import Path;validate.ROOT=Path(sys.argv[2]);validate.C=validate.ROOT/"content";validate.main()'
        r = subprocess.run([sys.executable, '-c', code, str(ROOT / 'tools'), str(stage)], capture_output=True, text=True, timeout=60)
        if r.returncode:
            raise ValueError('Content validation failed; source unchanged.\n' + (r.stdout + r.stderr)[-16000:])
        return r.stdout[-6000:]


def preview():
    from build_prototype import inject
    code, _ = inject((ROOT / 'engine/prototype/index.code.html').read_text(encoding='utf-8'))
    # artwork is loaded at run time by the engine's asset manager (design/rules/asset-loading.md); the editor serves the
    # repo under /repo/, so only the asset base changes
    from build_prototype import BASE_TOKEN
    if BASE_TOKEN not in code:
        raise ValueError('Engine asset base marker changed; update the editor preview before continuing.')
    code = code.replace(BASE_TOKEN, "'/repo/'")
    anchor = 'reset();draw();requestAnimationFrame(loop);'
    if code.count(anchor) != 1:
        raise ValueError('Engine preview hook changed; update editor bridge before continuing.')
    code = code.replace(anchor, (UI / 'bridge.js').read_text() + '\n' + anchor)
    # Freeze the simulation in edit mode; normal simulation is used for playtesting.
    loop = 'else{AM.blockT=0;step(dt);draw();drawAssetBadge()}'
    if code.count(loop) != 1:
        raise ValueError('Engine loop changed; update the editor preview before continuing.')
    code = code.replace(loop, 'else{AM.blockT=0;if(!window.roomEditor||window.roomEditor.playing)step(dt);draw();drawAssetBadge();if(window.roomEditor)window.roomEditor.overlay()}')
    code = code.replace('</head>', '<style>.wrap{max-width:none;padding:8px}.wrap>h1,.wrap>.sub,.keys,.pad,.note{display:none}</style></head>')
    return code


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def send(self, body, code=200, mime='application/json'):
        if not isinstance(body, bytes):
            body = (body if isinstance(body, str) else json.dumps(body)).encode()
        self.send_response(code)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        try:
            # Bind to localhost AND reject DNS-rebinding Host values.
            if self.headers.get('Host') not in (f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}'):
                return self.send({'error': 'Localhost only.'}, 403)
            path = unquote(urlparse(self.path).path)
            if path == '/api/levels':
                rows = []
                for p in sorted((ROOT / 'content/levels').rglob('*.level.json')):
                    if p.name.startswith('_'):
                        continue
                    d = json.loads(p.read_text())
                    rows.append({'path': str(p.relative_to(ROOT)), 'id': d['id'], 'title': d.get('title', d['id'])})
                return self.send({'levels': rows, 'token': TOKEN})
            if path == '/api/level':
                from urllib.parse import parse_qs
                p = level_path(parse_qs(urlparse(self.path).query)['path'][0])
                raw = p.read_bytes()
                return self.send({'document': json.loads(raw), 'revision': digest(raw)})
            if path == '/preview':
                return self.send(preview(), mime='text/html; charset=utf-8')
            if path.startswith('/repo/'):
                p = (ROOT / path[6:]).resolve()
                if not p.is_relative_to((ROOT / 'art').resolve()) or not p.is_file():
                    return self.send({'error': 'Not an art asset.'}, 404)
                import mimetypes
                return self.send(p.read_bytes(), mime=mimetypes.guess_type(p.name)[0] or 'application/octet-stream')
            name = 'index.html' if path == '/' else path.lstrip('/')
            if name not in ('index.html', 'editor.js', 'style.css'):
                return self.send({'error': 'Not found'}, 404)
            import mimetypes
            return self.send((UI / name).read_bytes(), mime=mimetypes.guess_type(name)[0] or 'text/plain')
        except Exception as e:
            self.send({'error': str(e)}, 400)

    def do_POST(self):
        try:
            host = self.headers.get('Host')
            if host not in (f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}') or self.headers.get('Origin') != 'http://' + host or self.headers.get('X-Editor-Token') != TOKEN:
                return self.send({'error': 'Invalid editor session.'}, 403)
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= MAX_BODY:
                raise ValueError('Invalid request size.')
            req = json.loads(self.rfile.read(length))
            if self.path != '/api/save':
                return self.send({'error': 'Not found'}, 404)
            p = level_path(req['path']); raw = p.read_bytes()
            if digest(raw) != req['revision']:
                return self.send({'error': 'File changed on disk. Save an export, then reload before merging your edits.'}, 409)
            previous = json.loads(raw)
            check_document(req['document'], previous)
            document = reconcile(req['document'], previous)
            if same(document, previous):
                # Opening and saving without edits must not touch the file (no reformatting, no 90.0 -> 90).
                return self.send({'revision': req['revision'], 'validation': 'No changes: file left untouched.', 'unchanged': True})
            report = validate_draft(str(p.relative_to(ROOT)), document)
            # Check again after validation in case another process edited the file.
            if digest(p.read_bytes()) != req['revision']:
                return self.send({'error': 'File changed during validation. Source unchanged.'}, 409)
            data = serialize(document, file_style(raw))
            fd, temp = tempfile.mkstemp(prefix='.room-editor-', dir=p.parent)
            try:
                with os.fdopen(fd, 'wb') as f:
                    f.write(data); f.flush(); os.fsync(f.fileno())
                os.replace(temp, p)
            finally:
                if os.path.exists(temp): os.unlink(temp)
            self.send({'revision': digest(data), 'validation': report})
        except Exception as e:
            self.send({'error': str(e)}, 400)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--port', type=int, default=8765)
    args = parser.parse_args()
    server = HTTPServer(('127.0.0.1', args.port), Handler)
    print(f'Room editor: http://127.0.0.1:{args.port}  (Ctrl+C to stop)', flush=True)
    print('Saves change this checkout only. Review git diff, then commit and merge.', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
