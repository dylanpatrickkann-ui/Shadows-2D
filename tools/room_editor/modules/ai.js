'use strict';
// AI collaboration: export a compact room context for ChatGPT (renders, room JSON, dependencies, exits, dialogue and
// trigger references, validation, revision hashes) and import structured room patches (shadows2d.room_patch/1,
// tools/room_patch.py). A patch is checked on the server against the current draft, previewed as a change list, then
// applied as ONE undoable edit; conflicting revisions are rejected and nothing changes.
(() => {
  const S = window.Studio; let el = {}, pending = null;
  async function exportContext() {
    if (!S.doc) return; el.exp.disabled = true; S.note('Building room context (render + validation)…');
    try {
      let validation = '';
      try { const v = await S.post('/api/validate', { path: S.path, document: S.doc }); validation = v.report; } catch (e) { validation = e.message; }
      const annotated = S.bridge().annotate();
      const r = await fetch('/api/context', { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Editor-Token': S.token },
        body: JSON.stringify({ path: S.path, revision: S.revision, document: S.doc, room: S.currentRoom().id, annotated, validation }) });
      if (!r.ok) throw Error((await r.json()).error);
      const blob = await r.blob(), name = (r.headers.get('Content-Disposition') || '').match(/filename="([^"]+)"/)?.[1] || 'room_context.zip';
      S.download(blob, name); el.last.textContent = `${name} · ${(blob.size / 1024).toFixed(0)} KB`; S.note(`Exported ${name} (${(blob.size / 1024).toFixed(0)} KB). Give ChatGPT the zip; ask for a shadows2d.room_patch/1 reply.`);
    } catch (e) { S.note('Context export failed: ' + e.message); } finally { el.exp.disabled = false; }
  }
  function show(rep) {
    el.diff.replaceChildren();
    const lines = [];
    for (const w of rep.warnings || []) lines.push('warning: ' + w);
    for (const e of rep.errors || []) lines.push('ERROR: ' + e);
    for (const c of rep.changes || []) {
      if (c.op === 'set') lines.push(`set    ${c.target} ${c.path}: ${JSON.stringify(c.before)} → ${JSON.stringify(c.after)}`);
      else if (c.op === 'merge') lines.push(`merge  ${c.target} keys ${c.keys.join(', ')}`);
      else if (c.op === 'add') lines.push(`add    ${c.target}`);
      else if (c.op === 'remove') lines.push(`remove ${c.target}`);
      else lines.push(`${c.op} ${c.target} ${c.path || ''}`);
    }
    el.diff.textContent = lines.join('\n') || 'No changes.';
  }
  async function check() {
    let patch; try { patch = JSON.parse(el.text.value); } catch (e) { return S.note('Patch: ' + e.message); }
    try {
      const rep = await S.post('/api/patch/check', { path: S.path, document: S.doc, patch });
      show(rep); pending = rep.ok ? { patch, rep } : null; el.apply.disabled = !rep.ok;
      if (rep.ok && patch.room !== S.currentRoom().id && S.doc.rooms.some(r => r.id === patch.room)) S.switchRoom(patch.room);
      S.note(rep.ok ? `Patch OK: ${rep.changes.length} change(s)${rep.rebased ? ' (rebased onto newer edits)' : ''}. Review, then Apply.` : rep.conflict ? 'Patch rejected: conflicting revision. Nothing changed.' : 'Patch rejected. Nothing changed.');
    } catch (e) { S.note(e.message); }
  }
  function apply() {
    if (!pending) return; const { patch, rep } = pending;
    const i = S.doc.rooms.findIndex(r => r.id === patch.room); if (i < 0) return S.note('Room vanished; check the patch again.');
    S.edit(() => { S.doc.rooms[i] = rep.room; });
    pending = null; el.apply.disabled = true; S.switchRoom(patch.room);
    S.note(`Applied patch to ${patch.room} as one undo step (Ctrl+Z reverts it). Save to validate and write the level.`);
  }
  S.ai = { exportContext, check, apply };
  S.register({ id: 'ai', title: 'AI', mount(panel) {
    const h1 = document.createElement('strong'); h1.textContent = 'Export room context for ChatGPT';
    const p1 = document.createElement('p'); p1.textContent = 'A zip with a clean whole-room render, the annotated view with object ids, room.json, asset dependencies, exits, dialogue and trigger references, validation output, the file and room sha256 and a patch template. ChatGPT needs nothing else from the repository to propose a room change.';
    el.exp = document.createElement('button'); el.exp.textContent = 'Export room context'; el.exp.onclick = exportContext;
    el.last = document.createElement('div'); el.last.className = 'hint';
    const h2 = document.createElement('strong'); h2.textContent = 'Import a room patch';
    el.text = document.createElement('textarea'); el.text.placeholder = '{"format": "shadows2d.room_patch/1", "level": …, "room": …, "base": {"room_sha256": …}, "ops": [...]}'; el.text.style.height = '150px';
    const file = document.createElement('input'); file.type = 'file'; file.accept = '.json,application/json'; file.onchange = async () => { if (file.files[0]) el.text.value = await file.files[0].text(); };
    const ck = document.createElement('button'); ck.textContent = 'Check & preview'; ck.onclick = check;
    el.apply = document.createElement('button'); el.apply.textContent = 'Apply (one undo step)'; el.apply.disabled = true; el.apply.onclick = apply;
    el.diff = document.createElement('div'); el.diff.className = 'diff';
    const r = document.createElement('div'); r.className = 'row'; r.append(ck, el.apply);
    const p2 = document.createElement('p'); p2.textContent = 'Only the values named by the patch change; every other field is kept. If the room changed since the export, the patch applies only when its expect values still match; otherwise it is rejected.';
    panel.append(h1, p1, el.exp, el.last, h2, file, el.text, r, el.diff, p2);
  } });
})();
