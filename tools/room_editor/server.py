#!/usr/bin/env python3
"""Shadows 2D room editor (developer studio). Run: python tools/room_editor/server.py [--port 8765].

Local only: binds 127.0.0.1, checks Host on every request and Host + Origin + a per-session token on every write.
Writes only level JSON under content/levels/ (validated, revision-checked, atomic, lossless) and prefab files under
content/prefabs/. Everything else (art, AI context registries, generated files) is read-only here.
"""
import argparse
import base64
import hashlib
import io
import json
import math
import mimetypes
import os
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import threading
import time
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse, unquote

ROOT = Path(__file__).resolve().parents[2]
UI = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / 'tools'))
sys.path.insert(0, str(UI))
TOKEN = secrets.token_urlsafe(32)
MAX_BODY = 24 * 1024 * 1024
HTTPServer = ThreadingHTTPServer
PREFAB_FORMAT = 'shadows2d.prefab/1'
WRITE_LOCK = threading.Lock()   # one write at a time (the server is threaded so thumbnails never block a save)



# ---------------------------------------------------------------- Animation Workbench data (read-only)
_CFX_CACHE = {}


def _cfx_sig():
    files = [ROOT / 'art/atlases/prototype/atlas_meta.json', ROOT / 'art/atlases/prototype/portraits.json', ROOT / 'engine/shared/charfx.js']
    for sub in ('costumes', 'actions', 'paired_actions', 'attachments', 'levels'):
        files += sorted((ROOT / 'content' / sub).rglob('*.json'))
    return tuple((str(f), f.stat().st_mtime_ns) for f in files if f.exists())


def charfx_library():
    """Everything the workbench needs to run the engine's resolver (engine/shared/charfx.js) on the real masters:
    costumes, semantic/paired actions, attachments, the atlas metas they use (+ image URLs), portraits, item-kit frames."""
    sig = _cfx_sig()
    if _CFX_CACHE.get('lib', (None,))[0] == sig:
        return _CFX_CACHE['lib'][1]
    sys.path.insert(0, str(ROOT / 'tools'))
    import charfx
    L = charfx.Library()
    meta = {}
    for c in L.COSTUMES.values():
        s = c.get('sheet') or {}
        for k in [s.get('atlas')] + list(s.get('merge') or []):
            if k in L.META:
                meta[k] = L.META[k]
    kits = {}
    for a in L.ATTACH.values():
        sp = a.get('sprite') or {}
        kp = ROOT / 'art/atlases/prototype' / f"{sp.get('kit')}.json"
        if sp and kp.exists():
            K = json.loads(kp.read_text(encoding='utf-8'))
            f = (K.get('frames') or {}).get(sp.get('frame'))
            if f:   # shadows2d.kit_atlas/1: x, y in atlas px; w, h logical px; res = atlas px per logical px
                kits[sp['frame']] = {**f, 'src': '/repo/art/atlases/prototype/' + K['atlas'] if K.get('atlas') else None}
    urls = {k: '/repo/art/atlases/prototype/' + m['src'] for k, m in meta.items() if m.get('src')}
    for k, m in meta.items():
        il = m.get('illustrated')
        if il and il.get('src'):
            urls[k + '#illustrated'] = '/repo/art/atlases/prototype/' + il['src']
    port = L.PORT or {}
    out = {'format': 'shadows2d.charfx_workbench/1', 'META': meta, 'COSTUMES': L.COSTUMES, 'ACTIONS': L.ACTIONS, 'PAIRED': L.PAIRED,
           'ATTACH': L.ATTACH, 'PORT': port, 'urls': urls, 'portrait_url': '/repo/art/atlases/prototype/' + port.get('src', 'portraits_atlas.png'),
           'kit_frames': kits}
    _CFX_CACHE['lib'] = (sig, out)
    return out


def charfx_coverage():
    sig = _cfx_sig()
    if _CFX_CACHE.get('cov', (None,))[0] == sig:
        return _CFX_CACHE['cov'][1]
    sys.path.insert(0, str(ROOT / 'tools'))
    import charfx
    rep = charfx.coverage()
    rep['art_needed'] = charfx.art_needed(rep)
    rep = json.loads(json.dumps(rep, default=sorted))
    _CFX_CACHE['cov'] = (sig, rep)
    return rep

class Conflict(Exception):
    """The file on disk is not the revision the edit was based on."""


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def canon_sha(v):
    return hashlib.sha256(json.dumps(v, sort_keys=True, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()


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
    editor_only = [k for r in doc['rooms'] for k in r if k.startswith('_editor')]
    if editor_only:
        raise ValueError('Editor-only data (scale reference, overlays) must never be saved into a level.')


def validate_draft(rel, doc):
    # Validate an isolated content copy, never temporarily replace the user's source.
    with tempfile.TemporaryDirectory(prefix='shadows-editor-check-') as td:
        stage = Path(td)
        shutil.copytree(ROOT / 'content', stage / 'content')
        for name in ('art', 'design', 'build'):
            if (ROOT / name).exists():
                (stage / name).symlink_to(ROOT / name, target_is_directory=True)
        (stage / rel).parent.mkdir(parents=True, exist_ok=True)
        (stage / rel).write_text(json.dumps(doc, ensure_ascii=False), encoding='utf-8')
        code = 'import sys;sys.path.insert(0,sys.argv[1]);import validate;from pathlib import Path;validate.ROOT=Path(sys.argv[2]);validate.C=validate.ROOT/"content";validate.main()'
        r = subprocess.run([sys.executable, '-c', code, str(ROOT / 'tools'), str(stage)], capture_output=True, text=True, timeout=60)
        if r.returncode:
            raise ValueError('Content validation failed; source unchanged.\n' + (r.stdout + r.stderr)[-16000:])
        return r.stdout[-6000:]


def atomic_write(p, data):
    mode = (p.stat().st_mode & 0o777) if p.exists() else 0o644   # keep the file's permissions (mkstemp makes 0600)
    fd, temp = tempfile.mkstemp(prefix='.room-editor-', dir=p.parent)
    try:
        with os.fdopen(fd, 'wb') as f:
            f.write(data); f.flush(); os.fsync(f.fileno())
        os.chmod(temp, mode)
        os.replace(temp, p)
    finally:
        if os.path.exists(temp): os.unlink(temp)


def save_level(rel, revision, document):
    """Lossless, validated, revision-checked, atomic save. Returns {revision, validation, unchanged?}."""
    p = level_path(rel); raw = p.read_bytes()
    if digest(raw) != revision:
        raise Conflict('File changed on disk. Save an export, then reload before merging your edits.')
    previous = json.loads(raw)
    check_document(document, previous)
    document = reconcile(document, previous)
    if same(document, previous):
        # Opening and saving without edits must not touch the file (no reformatting, no 90.0 -> 90).
        return {'revision': revision, 'validation': 'No changes: file left untouched.', 'unchanged': True}
    report = validate_draft(str(p.relative_to(ROOT)), document)
    # Check again after validation in case another process edited the file.
    if digest(p.read_bytes()) != revision:
        raise Conflict('File changed during validation. Source unchanged.')
    data = serialize(document, file_style(raw))
    atomic_write(p, data)
    return {'revision': digest(data), 'validation': report}


# ---------------------------------------------------------------- engine preview (the real game renderer)
def level_keys(code):
    """level id -> LEVELS key, read from the engine's own LEVELS definitions (covers levels missing from LEVEL_BY_ID)."""
    from proto_map import MAP
    out = {}
    for a, b, const in re.findall(r"(?:LEVELS\.(\w+)\s*=\s*\{|[{,]\s*(\w+)\s*:\s*\{)[^{}]*?rooms\s*:\s*buildLevel\(\s*(\w+)", code):
        ent = MAP.get(const)
        if ent and ent[0] == 'file' and ent[1].endswith('.level.json') and (ROOT / ent[1]).is_file():
            out[json.loads((ROOT / ent[1]).read_text(encoding='utf-8'))['id']] = a or b
    return out


def interaction_constants(code):
    """The engine's own reach tests, so the editor's interaction overlay matches the game."""
    m = re.search(r"const nearNpc=n=>Math\.abs\(p\.x-n\.x\)<(\d+)&&Math\.abs\(p\.z-n\.z\)<\(n\.sit\?(\d+):(\d+)\)", code)
    t = re.search(r"const near=o=>Math\.abs\(p\.x-o\.x\)<(\d+)&&Math\.abs\(p\.z-o\.z\)<\(o\.z<20\?(\d+):(\d+)\)", code)
    u = re.search(r"Math\.hypot\(at\.x-p\.x,at\.z-p\.z\)<(\d+)\*K", code)
    return {'npc': [int(x) for x in m.groups()] if m else None, 'thing': [int(x) for x in t.groups()] if t else None,
            'utility': int(u.group(1)) if u else None}


def preview():
    from build_prototype import inject, BASE_TOKEN
    code, _ = inject((ROOT / 'engine/prototype/index.code.html').read_text(encoding='utf-8'))
    # artwork is loaded at run time by the engine's asset manager (design/rules/asset-loading.md); the editor serves the
    # repo under /repo/, so only the asset base changes
    if BASE_TOKEN not in code:
        raise ValueError('Engine asset base marker changed; update the editor preview before continuing.')
    code = code.replace(BASE_TOKEN, "'/repo/'")
    # Renderer parity: record the LEVELS build options (per-room backdrop styles) the game passes for each level, so the
    # editor rebuilds a level exactly as the game does (tools/RENDER_ROOM.md "Browser renderer" discrepancy).
    hook = 'function buildLevel(L,opt){'
    if code.count(hook) != 1:
        raise ValueError('Engine buildLevel signature changed; update the editor preview before continuing.')
    code = code.replace(hook, hook + "if(L&&L.id){const B=(window.__editorBuildOpts||={});if(!(L.id in B))B[L.id]=opt?JSON.parse(JSON.stringify(opt)):null}")
    anchor = 'reset();draw();requestAnimationFrame(loop);'
    if code.count(anchor) != 1:
        raise ValueError('Engine preview hook changed; update editor bridge before continuing.')
    consts = ('window.__EDITOR_LEVEL_KEYS=' + json.dumps(level_keys(code)) + ';window.__EDITOR_REACH='
              + json.dumps(interaction_constants(code)) + ';\n')
    code = code.replace(anchor, consts + (UI / 'bridge.js').read_text() + '\n' + anchor)
    # Freeze the simulation in edit mode; normal simulation is used for playtesting.
    # (Phase 7C: the diagnostic recorder only records frames that are simulated, so edit mode leaves no input history)
    loop = 'else{AM.blockT=0;DIAG.frame(dt,keys,pressed);const a_=performance.now();step(dt);draw();drawAssetBadge();DIAG.perf(performance.now()-a_)}'
    if code.count(loop) != 1:
        raise ValueError('Engine loop changed; update the editor preview before continuing.')
    code = code.replace(loop, 'else{AM.blockT=0;const a_=performance.now();if(!window.roomEditor||window.roomEditor.playing){DIAG.frame(dt,keys,pressed);step(dt);if(window.roomEditor)window.roomEditor.playtestTick()}'
                              'draw();drawAssetBadge();if(window.roomEditor)window.roomEditor.overlay();DIAG.perf(performance.now()-a_)}')
    code = code.replace('</head>', '<style>.wrap{max-width:none;padding:8px}.wrap>h1,.wrap>.sub,.keys,.pad,.note{display:none}</style></head>')
    return code


# ---------------------------------------------------------------- Cinematic Director (Phase 5; design/rules/cinematics.md)
# Every interpretation of cinematic data goes through tools/cinefx.py (the build's compiler and the validator), so the
# Director never keeps an editor-only reading of the format. Writes are atomic and revision-checked.
def _cinefx():
    import cinefx
    return cinefx


def cine_list():
    C = _cinefx().Ctx()
    rows = []
    for cid, (f, lv) in sorted(C.cine_files.items()):
        d = C.cinematics[cid]
        rows.append({'id': cid, 'title': d.get('title', cid), 'level': lv, 'level_path': str((C.level_dirs[lv] / f"{lv}.level.json").relative_to(ROOT)),
                     'room': d.get('room'), 'format': 'timeline' if d.get('timeline') else 'template' if d.get('template') else 'steps'})
    return {'cinematics': rows, 'templates': {k: {'title': v.get('title'), 'params': v.get('params')} for k, v in C.templates.items()},
            'staging': {k: {'title': v.get('title'), 'roles': v.get('roles'), 'camera': v.get('camera')} for k, v in C.staging.items()},
            'vocabulary': _cinefx().vocab()}


def cine_compile(cid, document, C=None):
    X = _cinefx()
    C = C or X.Ctx()
    if cid not in C.cine_files:
        raise KeyError(f'unknown cinematic {cid}')
    out = []
    J, info = X.compile_cinematic(document, C, cid, out, preview=True)
    C.cinematics[cid] = document
    F = X.check_cinematic(cid, C, [])
    seen = set()
    F = [f for f in out + F if not (json.dumps(f, sort_keys=True) in seen or seen.add(json.dumps(f, sort_keys=True)))]
    return {'compiled': J, 'schedule': (info or {}).get('schedule') or {}, 'markers': (info or {}).get('markers') or document.get('markers') or {},
            'segments': (info or {}).get('segments') or [], 'findings': F}


def cine_get(cid):
    X = _cinefx()
    C = X.Ctx()
    if cid not in C.cine_files:
        raise KeyError(f'unknown cinematic {cid}')
    f, lv = C.cine_files[cid]
    raw = f.read_bytes()
    doc = json.loads(raw)
    res = cine_compile(cid, doc, C)
    room = C.room(lv, doc.get('room')) or {}
    J = res['compiled']
    character_of, action_ok, _ = X._actor_tools(J, lv, room, C)
    actors = {}
    for k in (J.get('actors') or {}):
        ch = character_of(k)
        actors[k] = {'character': ch, 'costumes': sorted(c for c, x in C.costumes.items() if x.get('character') == ch),
                     'actions': sorted(a for a in C.actions if ch and action_ok(ch, a)), 'portraits': sorted(C.portraits.get(ch, {}))}
    dlg = C.dialogues.get(J.get('dialogue')) if J.get('dialogue') else None
    nodes = {}
    for nid, n in ((dlg or {}).get('nodes') or {}).items():
        nodes[nid] = {'speaker': n.get('speaker'), 'lines': [l if isinstance(l, str) else f"{l.get('speaker')}: {l.get('text')}" for l in n.get('lines', [])],
                      'next': n.get('next'), 'choices': [{'text': c.get('text'), 'next': c.get('next'), 'if': c.get('if')} for c in n.get('choices') or []]}
    return {'document': doc, 'revision': X.sha(raw), 'level': lv, 'level_path': str((C.level_dirs[lv] / f"{lv}.level.json").relative_to(ROOT)),
            'path': str(f.relative_to(ROOT)), 'actors': actors, 'dialogue': {'id': J.get('dialogue'), 'nodes': nodes},
            'room': {'id': room.get('id'), 'props': [q.get('id') for q in room.get('props', []) if q.get('id')],
                     'lights': [q.get('id') for q in ((room.get('lighting') or {}) if isinstance(room.get('lighting'), dict) else {}).get('sources', [])],
                     'npcs': [{'id': n.get('id'), 'x': n.get('x'), 'y': n.get('y')} for n in room.get('npcs', [])], 'spawns': sorted(room.get('spawns') or {})},
            'cues': sorted(C.cues), 'attachments': sorted(C.attachments), 'paired': sorted(C.paired), **res}


def cine_new(level, cid, room, title):
    X = _cinefx()
    C = X.Ctx()
    if level not in C.level_dirs:
        raise ValueError(f'unknown level {level}')
    if not re.fullmatch(r'[a-z][a-z0-9_]*', cid or ''):
        raise ValueError('ids are snake_case')
    if cid in C.cinematics:
        raise ValueError(f'cinematic {cid} exists')
    if C.room(level, room) is None:
        raise ValueError(f'room {room!r} is not in {level}')
    d = C.level_dirs[level] / 'cinematics'
    d.mkdir(exist_ok=True)
    doc = {'format': 'shadows2d.cinematic/1', 'id': cid, 'title': title or cid, 'room': room, 'actors': {'hero': {'ref': 'hero'}},
           'timeline': {'tracks': [{'id': 'camera', 'kind': 'camera', 'clips': []}, {'id': 'hero', 'kind': 'actor', 'clips': []},
                                   {'id': 'dialogue', 'kind': 'dialogue', 'clips': []}], 'markers': {}}, 'end': []}
    atomic_write(d / f'{cid}.cinematic.json', (json.dumps(doc, indent=1, ensure_ascii=False) + '\n').encode('utf-8'))
    return cine_get(cid)


def cine_save(cid, document, revision):
    X = _cinefx()
    C = X.Ctx()
    res = cine_compile(cid, document, C)
    errs = [f for f in res['findings'] if f['severity'] == 'error']
    if errs:
        raise ValueError('Not saved: ' + '; '.join(f"[{f['code']}] {f['msg']}" for f in errs[:5]))
    try:
        rev = X.save_cinematic(cid, document, revision, X.Ctx())
    except X.PatchConflict as e:
        raise Conflict(str(e))
    return {'revision': rev, 'findings': res['findings']}


# ---------------------------------------------------------------- Dialogue editor + flag index (Phase 6A; design/rules/narrative.md)
# Every reading of dialogue data goes through tools/dialoguefx.py (the validator and the text form) and the flag index
# through tools/flagindex.py; the preview runs in the engine page (bridge.js dlg*). Saves are atomic and revision-checked.
def _narr():
    import narrcore, dialoguefx, flagindex
    return narrcore, dialoguefx, flagindex


def dlg_uses(ctx, did):
    """Where a dialogue is started from: NPCs, room intros, utilities, effects (for picking a preview room)."""
    out = []
    for lv, d in ctx.levels.items():
        for r in d.get('rooms', []):
            for n in r.get('npcs', []):
                for key in ('dialogue',):
                    if n.get(key) == did:
                        out.append({'level': lv, 'room': r.get('id'), 'npc': n.get('id'), 'via': 'npc'})
                for key in ('telepathy', 'charm'):
                    if isinstance(n.get(key), dict) and n[key].get('dialogue') == did:
                        out.append({'level': lv, 'room': r.get('id'), 'npc': n.get('id'), 'via': key})
            if r.get('intro_dialogue') == did:
                out.append({'level': lv, 'room': r.get('id'), 'via': 'intro'})
            if did in json.dumps(r.get('triggers', [])):
                out.append({'level': lv, 'room': r.get('id'), 'via': 'trigger'})
    return out


def dlg_list():
    Nc, D, _ = _narr()
    ctx = Nc.Ctx()
    rows = [{'id': k, 'title': d.get('title', k), 'level': ctx.dialogue_level.get(k), 'path': ctx.rel(ctx.dialogue_paths[k]),
             'nodes': len(d.get('nodes', {}))} for k, d in sorted(ctx.dialogues.items())]
    portraits = D._portraits() or {}
    return {'dialogues': rows, 'templates': {k: {'title': v['title'], 'doc': v.get('doc')} for k, v in D.templates().items()},
            'levels': {k: ctx.rel(p) for k, p in ctx.level_paths.items()},
            'speakers': sorted(ctx.speakers()), 'characters': sorted(ctx.characters), 'items': sorted(ctx.items),
            'flags': sorted(ctx.flag_decl), 'portraits': {k: sorted(v) for k, v in portraits.items()},
            'cinematics': sorted(ctx.cinematics), 'events': sorted(ctx.events), 'quests': sorted(ctx.quests),
            'effects': sorted(set(Nc.vocab()['effects']) | {'quest'}), 'conditions': sorted(set(Nc.vocab()['conditions']) | {'quest', 'objective'})}


def dlg_get(did):
    Nc, D, _ = _narr()
    ctx = Nc.Ctx()
    r = D.load(did, ctx)
    doc = r['document']
    return {**r, 'level_path': ctx.rel(ctx.level_paths[r['level']]) if r['level'] in ctx.level_paths else None,
            'findings': D.validate(doc, ctx, r['path']), 'layout': {**D.layout(doc), **(doc.get(D.LAYOUT_KEY) or {})},
            'auto_layout': D.layout(doc), 'text': D.to_text(D.semantic(doc)), 'uses': dlg_uses(ctx, did)}


# ---------------------------------------------------------------- Quests, encounters, interactions (Phase 6B; design/rules/narrative.md)
def _world():
    import narrcore, questfx, worldfx, dialoguefx
    return narrcore, questfx, worldfx, dialoguefx


def quest_list():
    Nc, Q, W, _ = _world()
    ctx = Nc.Ctx()
    return {'quests': [{'id': k, 'title': q.get('title'), 'status': q.get('status', 'implemented'), 'design': q.get('design'), 'lead': q.get('lead'),
                        'level': (q.get('scope') or {}).get('level'), 'path': ctx.rel(ctx.quest_paths[k])} for k, q in sorted(ctx.quests.items())],
            'types': Q.TYPES, 'unsupported': Q.UNSUPPORTED, 'triggers': Q.TRIGGERS, 'reward_effects': sorted(Q.REWARD_EFFECTS), 'categories': Q.CATEGORIES,
            'catalog': W.catalog(ctx), 'characters': sorted(ctx.characters), 'items': {k: v.get('kind') for k, v in ctx.items.items()},
            'npcs': sorted(ctx.npc_ids()), 'dialogues': sorted(ctx.dialogues), 'cinematics': sorted(ctx.cinematics), 'events': sorted(ctx.events),
            'levels': {k: ctx.rel(p) for k, p in ctx.level_paths.items()}, 'flags': sorted(ctx.flag_decl)}


def quest_view(Q, Nc, ctx, doc, path=None):
    return {'findings': Q.validate(doc, ctx, path), 'graph': Q.graph(doc), 'mermaid': Q.mermaid(doc)}


def quest_journal(doc, cfg):
    Nc, Q, _, _ = _world()
    ctx = Nc.Ctx()
    quests = {k: v for k, v in ctx.quests.items() if v.get('status', 'implemented') == 'implemented'}
    quests[doc['id']] = doc
    st = Nc.State.from_config({k: v for k, v in (cfg or {}).items() if k != 'quests'}, ctx)
    H = Q.Host(st, ctx, quests=quests, level=(doc.get('scope') or {}).get('level'))
    for q, s in ((cfg or {}).get('quests') or {}).items():
        Q.force_state(st, q, s, H)
    Q.tick(H)
    return {'journal': Q.journal(H), 'state': Q.state(doc['id'], H), 'objectives': Q.objectives(doc['id'], H), 'events': H.events}


# ---------------------------------------------------------------- Campaign editor, playtest configurations, AI packages (Phase 6C)
PLAYTEST_DIR = ROOT / 'design' / 'playtest'   # named test configurations: developer data, never content, never injected
PLAYTEST_KEYS = {'name', 'notes', 'level', 'room', 'spawn', 'hero', 'party', 'flags', 'clear_flags', 'inventory', 'equip', 'marks', 'hp', 'sanity', 'quests',
                 'abilities', 'encounter', 'invulnerable', 'unlimited_resources', 'overlays', 'event_log', 'condition_log',
                 'utilities', 'encounter_state', 'wallet'}   # Phase 7A overrides: never saved, never content


FIXTURE_DIR = ROOT / 'tests' / 'fixtures'   # Phase 7C: shared noncanonical fixtures (catalog.json, states/*.fixture.json)


def fixture_states():
    """Read-only state fixtures, listed in the playtest panel as 'fixture: <name>' (saving one makes a local copy)."""
    out = []
    for p in sorted((FIXTURE_DIR / 'states').glob('*.fixture.json')):
        raw = p.read_bytes()
        cfg = json.loads(raw)
        cfg = {k: v for k, v in cfg.items() if k in PLAYTEST_KEYS}
        out.append({'name': 'fixture: ' + p.name.split('.')[0], 'revision': digest(raw), 'config': cfg, 'fixture': True, 'readonly': True,
                    'file': str(p.relative_to(ROOT))})
    return out


def fixture_catalog():
    p = FIXTURE_DIR / 'catalog.json'
    return json.loads(p.read_text(encoding='utf-8')) if p.is_file() else {'builders': [], 'states': []}


def playtest_list():
    PLAYTEST_DIR.mkdir(parents=True, exist_ok=True)
    out = []
    for p in sorted(PLAYTEST_DIR.glob('*.playtest.json')):
        raw = p.read_bytes()
        out.append({'name': p.name.split('.')[0], 'revision': digest(raw), 'config': json.loads(raw)})
    return out + fixture_states()


def playtest_save(cfg, revision=None):
    name = cfg.get('name') or ''
    if not re.fullmatch(r'[a-z][a-z0-9_]*', name):
        raise ValueError('playtest names are snake_case')
    bad = set(cfg) - PLAYTEST_KEYS
    if bad:
        raise ValueError('unknown playtest keys: ' + ', '.join(sorted(bad)))
    PLAYTEST_DIR.mkdir(parents=True, exist_ok=True)
    p = PLAYTEST_DIR / f'{name}.playtest.json'
    if p.exists() and revision is not None and digest(p.read_bytes()) != revision:
        raise Conflict('This playtest configuration changed on disk. Reload it first.')
    if p.exists() and revision is None:
        raise Conflict(f'{name} exists: load it to overwrite it')
    data = (json.dumps({'format': 'shadows2d.playtest/1', **cfg}, indent=1, ensure_ascii=False) + '\n').encode('utf-8')
    atomic_write(p, data)
    return {'name': name, 'revision': digest(data), 'path': str(p.relative_to(ROOT))}


# ---------------------------------------------------------------- level context (ownership, dialogue, graph)
def ownership_for(rel):
    try:
        import generated_guard as G
        G.ROOT, G.LEDGER = ROOT, ROOT / 'content' / 'generated_ledger.json'
        return G.ownership(rel)
    except Exception as e:   # the ledger is advisory for the editor
        return {'_error': str(e)}


def level_extras(p):
    from room_graph import level_extras as extras
    dlg, cin = extras(p)
    return dlg, cin


def watch_groups(level_rel):
    """Cheap change signatures (path, mtime, size) for hot reload: the open level, its scene data (dialogue,
    cinematics), runtime atlases and metadata, the engine code and the prefab library."""
    lp = level_path(level_rel)
    groups = {'level': [lp], 'scene': [q for q in lp.parent.rglob('*.json') if q != lp],
              'art': list((ROOT / 'art/atlases/prototype').glob('*')), 'engine': [ROOT / 'engine/prototype/index.code.html'],
              'prefabs': list((ROOT / 'content/prefabs').glob('*.json'))}
    out = {}
    for k, files in groups.items():
        h = hashlib.sha1()
        for q in sorted(files):
            try:
                st = q.stat()
                h.update(f'{q.name}|{st.st_mtime_ns}|{st.st_size}\n'.encode())
            except OSError:
                pass
        out[k] = h.hexdigest()[:16]
    return out, digest(lp.read_bytes())


def dialogue_summary(dlg):
    out = []
    for d in dlg:
        nodes = d.get('nodes') or {}
        nodes = nodes if isinstance(nodes, dict) else {str(i): n for i, n in enumerate(nodes)}
        speakers = sorted({n.get('speaker') for n in nodes.values() if isinstance(n, dict) and n.get('speaker')})
        out.append({'id': d.get('id'), 'title': d.get('title'), 'nodes': len(nodes), 'speakers': speakers})
    return out


def room_refs(room):
    """Ids this room uses that live elsewhere: dialogue, cinematics, flags, items, levels, sprites, characters."""
    refs = {k: set() for k in ('dialogue', 'cinematic', 'flag', 'item', 'level', 'sprite', 'character', 'image')}
    keymap = {'start_dialogue': 'dialogue', 'dialogue': 'dialogue', 'intro_dialogue': 'dialogue', 'say': 'dialogue',
              'cinematic': 'cinematic', 'flag': 'flag', 'not_flag': 'flag', 'set_flag': 'flag', 'clear_flag': 'flag',
              'has_item': 'item', 'not_item': 'item', 'give_item': 'item', 'take_item': 'item', 'end_level': 'level',
              'sprite': 'sprite', 'character': 'character', 'image': 'image'}

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                if k.startswith('_'):
                    continue
                if k in keymap and isinstance(v, str):
                    refs[keymap[k]].add(v[7:] if v.startswith('@asset:') else v)
                if k in ('give_item', 'take_item') and isinstance(v, dict) and v.get('id'):
                    refs['item'].add(v['id'])
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
    walk(room)
    return {k: sorted(v) for k, v in refs.items() if v}


def asset_dependencies(room):
    """Runtime files the room draws: kit atlases of its sprites, painted plates, NPC character packages."""
    import assets as A
    cat = A.catalog()
    by_frame = {}
    for it in cat['items']:
        if it['kind'] == 'kit_frame':
            it = {**it, **cat['kits'][it['kit']]}
            by_frame.setdefault((it['atlas'], it['id']), it)
            by_frame.setdefault((None, it['id']), it)
    deps, seen = [], set()

    def add(d):
        k = json.dumps(d, sort_keys=True)
        if k not in seen:
            seen.add(k); deps.append(d)
    for e in (room.get('background') or []) + (room.get('props') or []):
        for spr in [e.get('sprite')] + [s.get('sprite') for s in e.get('states') or [] if isinstance(s, dict)]:
            if not spr:
                continue
            it = by_frame.get((e.get('atlas'), spr)) or by_frame.get((None, spr))
            add({'type': 'sprite', 'id': spr, 'atlas': e.get('atlas') or (it or {}).get('atlas'),
                 'image': (it or {}).get('image'), 'px': (it or {}).get('px'), 'res': (it or {}).get('res'),
                 'approval': (it or {}).get('approval', 'unknown')})
    for k in ('painted', 'painting'):
        v = room.get(k)
        if isinstance(v, dict):
            for s in v.values():
                if isinstance(s, str) and re.search(r'\.(png|webp|jpg)$', s):
                    add({'type': 'plate', 'image': s[7:] if s.startswith('@asset:') else s})
    chars = {c['id']: c for c in (_jload(ROOT / 'ai_context/registry/characters.json') or {}).get('characters', [])}
    for n in room.get('npcs') or []:
        cid = n.get('character') or n.get('id')
        c = chars.get(cid)
        add({'type': 'character', 'id': cid, 'packages': (c or {}).get('packages', []),
             'pack': (c or {}).get('pack'), 'preview': (c or {}).get('preview')})
    return deps


def _jload(p):
    try:
        return json.loads(Path(p).read_text(encoding='utf-8'))
    except (OSError, ValueError):
        return None


def render_draft(level_doc, room_id, out_png):
    """Clean whole-room render of the (possibly unsaved) draft with tools/render_room.py."""
    d = ROOT / 'build/editor_cache/drafts' / level_doc['id']
    d.mkdir(parents=True, exist_ok=True)
    lp = d / f"{level_doc['id']}.level.json"
    lp.write_text(json.dumps(level_doc, ensure_ascii=False), encoding='utf-8')
    r = subprocess.run([sys.executable, str(ROOT / 'tools/render_room.py'), str(lp), room_id, '-o', str(out_png)],
                       cwd=ROOT, capture_output=True, text=True, timeout=240)
    if r.returncode or not Path(out_png).is_file():
        raise ValueError('render_room failed: ' + (r.stderr.strip().splitlines() or ['no output'])[-1])
    return r.stdout


def room_context(rel, revision, doc, room_id, annotated=None, validation=None):
    """Compact ChatGPT package for one room: README.md, room.json, renders, dependencies, references, patch template."""
    from room_graph import graph
    from PIL import Image
    p = level_path(rel)
    room = next((r for r in doc['rooms'] if r.get('id') == room_id), None)
    if room is None:
        raise ValueError('Unknown room.')
    dlg, cin = level_extras(p)
    g = graph(doc, dlg, cin)
    sha = canon_sha(room)
    refs = room_refs(room)
    dsum = {d['id']: d for d in dialogue_summary(dlg)}
    deps = asset_dependencies(room)
    owner = {k: v for k, v in ownership_for(rel).items() if k in ('header', f'room:{room_id}')}
    exits_out = [e for e in g['edges'] if e['from'] == room_id]
    exits_in = [e for e in g['edges'] if e['to'] == room_id and e['from'] != room_id]
    issues = [i for i in g['issues'] if i.get('room') == room_id]
    zbuf = io.BytesIO()
    with zipfile.ZipFile(zbuf, 'w', zipfile.ZIP_DEFLATED) as z:
        files = []
        with tempfile.TemporaryDirectory() as td:
            png = Path(td) / 'clean.png'
            try:
                render_draft(doc, room_id, png)
                im = Image.open(png).convert('RGB')
                if im.width > 1600:
                    im = im.resize((1600, round(im.height * 1600 / im.width)), Image.LANCZOS)
                b = io.BytesIO(); im.save(b, 'WEBP', quality=82); z.writestr('room_clean.webp', b.getvalue()); files.append('room_clean.webp')
                render_note = 'room_clean.webp: whole room at game scale (tools/render_room.py), no guides.'
            except Exception as e:
                render_note = f'room_clean.webp: not produced ({e}).'
        if annotated and annotated.startswith('data:image/png;base64,'):
            raw = base64.b64decode(annotated.split(',', 1)[1])
            im = Image.open(io.BytesIO(raw)).convert('RGB')
            b = io.BytesIO(); im.save(b, 'WEBP', quality=85); z.writestr('room_annotated.webp', b.getvalue()); files.append('room_annotated.webp')
        z.writestr('room.json', json.dumps(room, indent=1, ensure_ascii=False) + '\n')
        disk_room = next((r for r in json.loads(p.read_bytes()).get('rooms', []) if r.get('id') == room_id), None)
        saved = revision == digest(p.read_bytes()) and disk_room is not None and canon_sha(disk_room) == sha
        meta = {'format': 'shadows2d.room_context/1', 'level': doc['id'], 'room': room_id, 'file': rel,
                'file_sha256': revision, 'room_sha256': sha, 'saved': saved,
                'git': _git_head(), 'ownership': owner, 'exits_out': exits_out, 'exits_in': exits_in,
                'references': refs, 'dialogue': [dsum.get(i, {'id': i, 'missing': True}) for i in refs.get('dialogue', [])],
                'assets': deps, 'graph_issues': issues, 'validation': (validation or '')[-4000:]}
        z.writestr('context.json', json.dumps(meta, indent=1, ensure_ascii=False) + '\n')
        template = {'format': 'shadows2d.room_patch/1', 'level': doc['id'], 'room': room_id,
                    'base': {'room_sha256': sha, 'file_sha256': revision},
                    'ops': [{'op': 'set', 'target': 'props/<id>', 'path': 'pos.x', 'value': 0, 'expect': 0}],
                    'notes': 'Describe the change.'}
        z.writestr('patch_template.json', json.dumps(template, indent=1) + '\n')
        z.writestr('README.md', context_readme(meta, room, render_note, files))
    return zbuf.getvalue()


def _git_head():
    try:
        r = subprocess.run(['git', 'rev-parse', 'HEAD'], cwd=ROOT, capture_output=True, text=True, timeout=5)
        return r.stdout.strip() or None
    except OSError:
        return None


def context_readme(meta, room, render_note, files):
    L = [f"# Room context: {meta['level']} / {meta['room']}", '',
         f"Source `{meta['file']}` · file sha256 `{meta['file_sha256'][:16]}…` · room sha256 `{meta['room_sha256']}`"
         f" · git `{(meta['git'] or 'unknown')[:12]}`" + ('' if meta['saved'] else ' · **unsaved editor draft**'), '',
         'Files: `room.json` (the room exactly as in the level master), `context.json` (machine-readable facts below), '
         + ', '.join(f'`{f}`' for f in files) + ', `patch_template.json`.', '', render_note,
         'room_annotated.webp: the editor view with object ids (camera view, not the whole room).' if 'room_annotated.webp' in files else '', '',
         '## Reply with a room patch', '',
         'Change only what is needed, as a `shadows2d.room_patch/1` JSON (see `patch_template.json`; spec: `tools/room_patch.py`).',
         'Keep `base.room_sha256` exactly. Address objects as `props/<id>`, `npcs/<id>`, `colliders/<id>`, `triggers/<id>`,',
         '`exits/<id>`, `lights/<id>`, `spawns/<name>` or `room`. Give `expect` (the current value) on every `set` so the',
         'patch still applies if someone edits another part of the room meanwhile. Coordinates are level units: x right,',
         'y = floor depth (bigger = nearer the camera), feet positions. Never set combat numbers; use only effects and',
         'conditions listed in `ai_context/registry/engine_capabilities.json`.', '',
         f"Ownership: {json.dumps(meta['ownership']) if meta['ownership'] else 'hand-owned (no generator).'}", '',
         '## Exits', '']
    for e in meta['exits_out']:
        L.append(f"- → `{e['to']}`" + (f"#{e['spawn']}" if e.get('spawn') else '') + f" via {e['via']} `{e.get('id') or ''}`"
                 + (' (conditional)' if e.get('conditional') else ''))
    for e in meta['exits_in']:
        L.append(f"- ← from `{e['from'] or '(dialogue/cinematic)'}` via {e['via']}")
    L += ['', '## References', '']
    for k, v in meta['references'].items():
        L.append(f"- {k}: " + ', '.join(f'`{x}`' for x in v[:40]) + (' …' if len(v) > 40 else ''))
    if meta['dialogue']:
        L += ['', '## Dialogue used here', '']
        for d in meta['dialogue']:
            L.append(f"- `{d['id']}`: " + ('MISSING' if d.get('missing') else f"{d['nodes']} nodes, speakers {', '.join(d['speakers'])}"))
    L += ['', '## Assets', '']
    for a in meta['assets']:
        if a['type'] == 'sprite':
            L.append(f"- sprite `{a['id']}` in `{a.get('atlas')}` ({a.get('px')} px, density {a.get('res')}; approval {a.get('approval')})")
        elif a['type'] == 'plate':
            L.append(f"- painted plate `{a['image']}`")
        else:
            L.append(f"- character `{a['id']}`: packages {', '.join(a['packages']) or 'none'}; pack `{a.get('pack')}`")
    if meta['graph_issues'] or meta['validation']:
        L += ['', '## Warnings', '']
        for i in meta['graph_issues']:
            L.append(f"- {i['severity']}: {i['message']}")
        if meta['validation']:
            L += ['', '```', meta['validation'].strip()[-2500:], '```']
    return '\n'.join(x for x in L if x is not None) + '\n'


# ---------------------------------------------------------------- prefabs
def prefab_dir():
    return ROOT / 'content' / 'prefabs'


def list_prefabs():
    out = []
    for p in sorted(prefab_dir().glob('*.prefab.json')) if prefab_dir().is_dir() else []:
        d = _jload(p)
        if isinstance(d, dict):
            out.append({'path': p.relative_to(ROOT).as_posix(), 'revision': digest(p.read_bytes()), 'prefab': d})
    return out


def save_prefab(prefab, revision=None):
    if not isinstance(prefab, dict) or prefab.get('format') != PREFAB_FORMAT:
        raise ValueError(f'A prefab must have format {PREFAB_FORMAT}.')
    pid = prefab.get('id')
    if not isinstance(pid, str) or not re.fullmatch(r'[a-z][a-z0-9_]*', pid):
        raise ValueError('Prefab ids are snake_case.')
    if not isinstance(prefab.get('objects'), dict) or not any(prefab['objects'].values()):
        raise ValueError('A prefab needs objects.')
    p = prefab_dir() / f'{pid}.prefab.json'
    if p.is_file():
        if digest(p.read_bytes()) != revision:
            raise Conflict(f'Prefab {pid} already exists (or changed on disk). Reload prefabs or pick another id.')
    elif revision:
        raise Conflict(f'Prefab {pid} was deleted on disk.')
    rel = p.relative_to(ROOT).as_posix()
    report = validate_draft(rel, prefab)
    p.parent.mkdir(parents=True, exist_ok=True)
    data = (json.dumps(prefab, indent=1, ensure_ascii=False) + '\n').encode('utf-8')
    if p.is_file() and digest(p.read_bytes()) != revision:
        raise Conflict('Prefab changed during validation.')
    atomic_write(p, data)
    return {'path': rel, 'revision': digest(data), 'validation': report}


# ---------------------------------------------------------------- HTTP
class Handler(BaseHTTPRequestHandler):
    def log_message(self, *_):
        pass

    def send(self, body, code=200, mime='application/json', extra=None):
        if not isinstance(body, bytes):
            body = (body if isinstance(body, str) else json.dumps(body)).encode()
        self.send_response(code)
        self.send_header('Content-Type', mime)
        self.send_header('Content-Length', str(len(body)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('X-Content-Type-Options', 'nosniff')
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(body)

    def local_host(self):
        return self.headers.get('Host') in (f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}')

    def do_GET(self):
        try:
            # Bind to localhost AND reject DNS-rebinding Host values.
            if not self.local_host():
                return self.send({'error': 'Localhost only.'}, 403)
            url = urlparse(self.path)
            path, q = unquote(url.path), {k: v[0] for k, v in parse_qs(url.query).items()}
            if path == '/api/levels':
                rows = []
                for p in sorted((ROOT / 'content/levels').rglob('*.level.json')):
                    if p.name.startswith('_'):
                        continue
                    d = json.loads(p.read_text())
                    rows.append({'path': str(p.relative_to(ROOT)), 'id': d['id'], 'title': d.get('title', d['id'])})
                return self.send({'levels': rows, 'token': TOKEN})
            if path == '/api/level':
                p = level_path(q['path'])
                raw = p.read_bytes()
                doc = json.loads(raw)
                rel = str(p.relative_to(ROOT))
                dlg, cin = level_extras(p)
                flags = _jload(ROOT / 'content/flags.json') or {}
                flag_ids = [f['id'] for f in flags.get('flags', [])] + [f"{g['id']}_{v}" for g in flags.get('groups', []) for v in g['values']]
                return self.send({'document': doc, 'revision': digest(raw), 'ownership': ownership_for(rel),
                                  'dialogues': dialogue_summary(dlg), 'cinematics': [{'id': c.get('id'), 'room': c.get('room')} for c in cin],
                                  'flags': sorted(flag_ids)})
            if path == '/api/changes':        # hot reload poll (tools/room_editor/README.md, "Hot reload")
                groups, rev = watch_groups(q['path'])
                return self.send({'groups': groups, 'revision': rev})
            if path == '/api/assets':
                import assets as A
                return self.send(A.catalog())
            if path == '/api/prefabs':
                return self.send({'prefabs': list_prefabs()})
            if path == '/api/templates':
                return self.send(json.loads((UI / 'templates.json').read_text(encoding='utf-8')))
            if path.startswith('/api/thumb'):
                import assets as A
                if path == '/api/thumb':
                    return self.send(A.thumb_frame(q['kit'], q['frame'], q.get('s', 96)), mime='image/webp', extra={'Cache-Control': 'max-age=3600'})
                if path == '/api/thumb_anim':
                    data, n = A.thumb_anim(q['meta'], q.get('anim'), q.get('actor'), q.get('s', 96))
                    return self.send(data, mime='image/webp', extra={'X-Frames': str(n)})
                if path == '/api/thumb_portrait':
                    return self.send(A.thumb_portrait(q['char'], q['expr'], q.get('s', 96)), mime='image/webp')
                if path == '/api/thumb_plate':
                    return self.send(A.thumb_plate(q['path'], q.get('s', 160)), mime='image/webp')
            if path == '/shared/cine_vocabulary.json':
                return self.send((ROOT / 'engine/shared/cine_vocabulary.json').read_bytes())
            if path == '/api/cine/list':
                return self.send(cine_list())
            if path == '/api/cine/get':
                return self.send(cine_get(q['id']))
            if path == '/shared/charfx.js':   # the engine's own character runtime (Animation Workbench)
                return self.send((ROOT / 'engine/shared/charfx.js').read_bytes(), mime='text/javascript')
            if path == '/api/charfx/library':
                return self.send(charfx_library())
            if path == '/api/charfx/coverage':
                return self.send(charfx_coverage())
            if path == '/api/perf':           # Phase 7B: committed baseline, budgets and the latest local budget check
                def _j(rel):
                    f = ROOT / rel
                    return json.loads(f.read_text()) if f.is_file() else None
                bc = _j('build/reports/perf/budget_check.json') or {}
                base = _j('design/infrastructure/perf_baseline.json') or {}
                return self.send({'budgets': _j('design/infrastructure/perf_budgets.json'), 'warnings': bc.get('warnings', []),
                                  'profiles': {k: v.get('summary') for k, v in (base.get('profiles') or {}).items()}})
            if path == '/api/dlg/list':
                return self.send(dlg_list())
            if path == '/api/dlg/get':
                return self.send(dlg_get(q['id']))
            if path == '/api/dlg/find':
                return self.send({'hits': _narr()[1].find(q.get('q', ''))})
            if path == '/api/flags/search':
                return self.send({'flags': _narr()[2].Index().search(q.get('q', ''))})
            if path == '/api/flags/show':
                return self.send(_narr()[2].Index().flag(q['id']))
            if path == '/api/flags/findings':
                return self.send({'findings': _narr()[2].Index().findings()})
            if path == '/api/quest/list':
                return self.send(quest_list())
            if path == '/api/quest/get':
                Nc, Q, W, _ = _world()
                ctx = Nc.Ctx()
                r = Q.load(q['id'], ctx)
                return self.send({**r, **quest_view(Q, Nc, ctx, r['document'], r['path'])})
            if path == '/api/world/catalog':
                Nc, Q, W, _ = _world()
                return self.send(W.catalog())
            if path == '/shared/questfx.js':
                return self.send((ROOT / 'engine/shared/questfx.js').read_bytes(), mime='text/javascript')
            if path == '/api/campaign/model':
                import campaignfx as CF, narrcore as Nc
                ctx = Nc.Ctx()
                m = CF.model(ctx)
                return self.send({'model': m, 'graph': CF.graph(m), 'overview': CF.overview(m), 'progress': CF.progress(m),
                                  'findings': CF.check_model(m, ctx) + CF.continuity(ctx, m), 'indicators': CF.INDICATORS,
                                  'levels': {k: str(p.relative_to(ROOT)) for k, p in ctx.level_paths.items()}})
            if path == '/api/playtest/list':
                return self.send({'configs': playtest_list()})
            if path == '/api/fixtures':           # Phase 7C: the shared fixture catalog (tests/fixtures/catalog.json)
                return self.send({'catalog': fixture_catalog(), 'states': fixture_states()})
            if path == '/preview':
                return self.send(preview(), mime='text/html; charset=utf-8')
            if path.startswith('/repo/'):
                p = Path(os.path.normpath(ROOT / path[6:]))   # normalised (no ..), symlinked art folders allowed
                ok = p.is_relative_to(ROOT / 'art') or p.is_relative_to(ROOT / 'ai_context/previews')
                if not ok or not p.is_file():
                    return self.send({'error': 'Not an art asset.'}, 404)
                return self.send(p.read_bytes(), mime=mimetypes.guess_type(p.name)[0] or 'application/octet-stream')
            name = 'index.html' if path == '/' else path.lstrip('/')
            allowed = {'index.html', 'editor.js', 'style.css'} | {f'modules/{m.name}' for m in (UI / 'modules').glob('*.js')}
            if name not in allowed:
                return self.send({'error': 'Not found'}, 404)
            return self.send((UI / name).read_bytes(), mime=mimetypes.guess_type(name)[0] or 'text/plain')
        except KeyError as e:
            self.send({'error': f'Missing parameter {e}'}, 400)
        except Exception as e:
            self.send({'error': str(e)}, 400)

    def do_POST(self):
        try:
            host = self.headers.get('Host')
            if not self.local_host() or self.headers.get('Origin') != 'http://' + host or self.headers.get('X-Editor-Token') != TOKEN:
                return self.send({'error': 'Invalid editor session.'}, 403)
            length = int(self.headers.get('Content-Length', '0'))
            if not 0 < length <= MAX_BODY:
                raise ValueError('Invalid request size.')
            req = json.loads(self.rfile.read(length))
            route = urlparse(self.path).path
            if route == '/api/save':
                with WRITE_LOCK:
                    return self.send(save_level(req['path'], req['revision'], req['document']))
            if route == '/api/validate':
                p = level_path(req['path'])
                try:
                    return self.send({'ok': True, 'report': validate_draft(str(p.relative_to(ROOT)), req['document'])})
                except ValueError as e:
                    return self.send({'ok': False, 'report': str(e)})
            if route == '/api/graph':
                from room_graph import graph
                p = level_path(req['path'])
                return self.send(graph(req['document'], *level_extras(p)))
            if route == '/api/patch/check':
                import room_patch
                level_path(req['path'])
                rep = room_patch.check(req['document'], req['patch'])
                return self.send(rep)
            if route == '/api/context':
                data = room_context(req['path'], req['revision'], req['document'], req['room'], req.get('annotated'), req.get('validation'))
                name = f"{req['document']['id']}__{req['room']}__context.zip".replace('/', '_').replace(',', '_')
                return self.send(data, mime='application/zip', extra={'Content-Disposition': f'attachment; filename="{name}"'})
            if route == '/api/cine/compile':
                return self.send(cine_compile(req['id'], req['document']))
            if route == '/api/cine/save':
                with WRITE_LOCK:
                    return self.send(cine_save(req['id'], req['document'], req['revision']))
            if route == '/api/cine/new':
                with WRITE_LOCK:
                    return self.send(cine_new(req['level'], req['id'], req['room'], req.get('title')))
            if route == '/api/cine/patch':
                X = _cinefx()
                C = X.Ctx()
                try:
                    return self.send(X.check_patch(req['patch'], C, req.get('document'), req.get('revision')))
                except X.PatchConflict as e:
                    raise Conflict(str(e))
            if route == '/api/cine/context':
                data = _cinefx().context_package(req['id'], annotated=req.get('annotated'))
                return self.send(data, mime='application/zip', extra={'Content-Disposition': f'attachment; filename="{req["id"]}__cinematic_context.zip"'})
            if route == '/api/dlg/validate':
                Nc, D, _ = _narr()
                ctx = Nc.Ctx()
                doc = req['document']
                return self.send({'findings': D.validate(doc, ctx, req.get('id')), 'auto_layout': D.layout(doc), 'text': D.to_text(D.semantic(doc))})
            if route == '/api/dlg/parse':   # structured text -> document (key order of the open document kept)
                Nc, D, _ = _narr()
                try:
                    doc = D.from_text(req['text'], req.get('base'))
                except ValueError as e:
                    return self.send({'error': str(e)}, 400)
                if req.get('base') and D.LAYOUT_KEY in req['base']:
                    doc[D.LAYOUT_KEY] = req['base'][D.LAYOUT_KEY]
                return self.send({'document': doc, 'findings': D.validate(doc, Nc.Ctx(), req.get('id'))})
            if route == '/api/dlg/save':
                Nc, D, _ = _narr()
                with WRITE_LOCK:
                    try:
                        return self.send(D.save(req['id'], req['document'], req['revision']))
                    except D.Conflict as e:
                        raise Conflict(str(e))
            if route == '/api/dlg/new':
                Nc, D, _ = _narr()
                with WRITE_LOCK:
                    D.create(req['level'], req['id'], req.get('template') or 'linear', {k: req[k] for k in ('speaker', 'hero', 'title') if req.get(k)})
                return self.send(dlg_get(req['id']))
            if route == '/api/flags/rename':
                Nc, D, F = _narr()
                with WRITE_LOCK:
                    try:
                        return self.send(F.rename(req['old'], req['new'], apply=bool(req.get('apply')), revisions=req.get('revisions')))
                    except D.Conflict as e:
                        raise Conflict(str(e))
            if route == '/api/quest/validate':
                Nc, Q, W, _ = _world()
                ctx = Nc.Ctx()
                ctx.quests[req['document'].get('id')] = req['document']
                return self.send(quest_view(Q, Nc, ctx, req['document'], req.get('path')))
            if route == '/api/quest/save':
                Nc, Q, W, D = _world()
                with WRITE_LOCK:
                    try:
                        return self.send(Q.save(req['id'], req['document'], req['revision']))
                    except D.Conflict as e:
                        raise Conflict(str(e))
            if route == '/api/quest/new':
                Nc, Q, W, _ = _world()
                with WRITE_LOCK:
                    doc = req.get('document') or W.instantiate(req['template'], req['id'], req.get('params') or {}, kind='quest')
                    return self.send(Q.create(doc))
            if route == '/api/quest/instantiate':   # preview a template instance (nothing written)
                Nc, Q, W, _ = _world()
                return self.send({'document': W.instantiate(req['template'], req['id'], req.get('params') or {}, kind=req.get('kind'))})
            if route == '/api/quest/journal':
                return self.send(quest_journal(req['document'], req.get('state') or {}))
            if route == '/api/world/check':   # a level draft: encounter + interaction findings and exploration points
                Nc, Q, W, _ = _world()
                ctx = Nc.Ctx()
                p = level_path(req['path'])
                lid = req['document']['id']
                ctx.levels[lid] = req['document']
                ctx.level_paths[lid] = p
                return self.send({'findings': W.check_level(lid, ctx), 'points': W.exploration_points(lid, ctx, req.get('room'))})
            if route == '/api/campaign/simulate':
                import campaignfx as CF, narrcore as Nc
                res = CF.simulate(Nc.Ctx(), req.get('levels'), int(req.get('max_states') or 6000), bool(req.get('chain')))
                return self.send({'results': res, 'findings': CF.progression_findings(res)})
            if route == '/api/playtest/save':
                with WRITE_LOCK:
                    return self.send(playtest_save(req['config'], req.get('revision')))
            if route == '/api/diagnostic':      # Phase 7C: save a diagnostic package (build/diagnostics/, developer data)
                pkg = req.get('package') or {}
                if pkg.get('format') != 'shadows2d.diagnostic/1':
                    raise ValueError('not a shadows2d.diagnostic/1 package')
                d = ROOT / 'build' / 'diagnostics'
                d.mkdir(parents=True, exist_ok=True)
                name = re.sub(r'[^a-z0-9_]+', '_', f"{pkg.get('level')}_{pkg.get('room')}_{int(time.time())}".lower()) + '.diag.json'
                (d / name).write_text(json.dumps(pkg), encoding='utf-8')
                return self.send({'saved': f'build/diagnostics/{name}', 'bytes': (d / name).stat().st_size})
            if route == '/api/narrative/context':
                import narrative_context as NC
                return self.send(NC.package(req['kind'], req['id']))
            if route == '/api/narrative/patch':   # check only: the Studio applies the result as one undoable edit, then saves
                import narrative_context as NC, dialoguefx as D
                try:
                    return self.send(NC.check_patch(req['patch'], None, req.get('current')))
                except D.Conflict as e:
                    raise Conflict(str(e))
            if route == '/api/prefab':
                with WRITE_LOCK:
                    return self.send(save_prefab(req['prefab'], req.get('revision')))
            if route == '/api/ownership/adopt':
                rel = str(level_path(req['path']).relative_to(ROOT))
                unit = req['unit']
                if not unit.startswith(rel + '#'):
                    raise ValueError('Only units of the open level can be adopted here.')
                import generated_guard as G
                G.ROOT, G.LEDGER = ROOT, ROOT / 'content' / 'generated_ledger.json'
                with WRITE_LOCK:
                    G.adopt(unit, 'adopted in the room editor: hand-owned, the generator no longer writes it')
                return self.send({'ownership': ownership_for(rel)})
            return self.send({'error': 'Not found'}, 404)
        except Conflict as e:
            self.send({'error': str(e)}, 409)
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
