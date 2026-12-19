// Upload each full-resolution review page as its own un-zipped artifact (opens directly in a phone browser) and write
// build/visual_review/links.json for `visual_review.py publish`. Run by .github/workflows/ai-context.yml through
// actions/github-script, whose process carries the artifact credentials. One call per file: upload-artifact@v7 takes a
// single un-zipped file per step, and the number of changed levels varies.
import fs from 'node:fs';
import path from 'node:path';
import {pathToFileURL} from 'node:url';

const WORK = path.resolve('build/visual_review'), RETENTION = JSON.parse(fs.readFileSync('tools/ai_context_config.json', 'utf8')).gallery.full_retention_days;

export async function uploadPages({core, run, client}) {
  if (!client) {
    const main = JSON.parse(fs.readFileSync(path.join(WORK, 'node/node_modules/@actions/artifact/package.json'), 'utf8')).main;
    const lib = await import(pathToFileURL(path.join(WORK, 'node/node_modules/@actions/artifact', main)));
    client = new lib.DefaultArtifactClient();
  }
  const dir = path.join(WORK, 'full'), links = [];
  for (const name of fs.readdirSync(dir).filter(f => f.endsWith('.html')).sort()) {
    try {
      const r = await client.uploadArtifact(name, [path.join(dir, name)], dir, {retentionDays: RETENTION, skipArchive: true});
      links.push({name, id: r.id, size: fs.statSync(path.join(dir, name)).size, run});
    } catch (e) {   // this level keeps the page it had; its old artifact stays linked, so it is not deleted
      core.warning(`could not upload ${name}: ${e.message}`);
    }
  }
  fs.writeFileSync(path.join(WORK, 'links.json'), JSON.stringify(links, null, 1));
  core.info(`uploaded ${links.length} page(s)`);
  return links;
}
