// Netlify Function: saves wiki edits by committing to the GitHub repository.
// Environment variables (set in Netlify): EDIT_PASSWORD, GITHUB_TOKEN, GITHUB_REPO (owner/name), GITHUB_BRANCH (optional, default main)
import crypto from 'node:crypto';

const DATA = 'data/wiki.json';

function same(a, b){
  const x = crypto.createHash('sha256').update(String(a)).digest();
  const y = crypto.createHash('sha256').update(String(b)).digest();
  return crypto.timingSafeEqual(x, y);
}
const json = (status, obj) => new Response(JSON.stringify(obj), {status, headers: {'Content-Type': 'application/json; charset=utf-8'}});

function dump(D){
  const out = ['{'];
  const keys = Object.keys(D);
  keys.forEach((k, n) => {
    const v = D[k], comma = n < keys.length - 1 ? ',' : '';
    if (Array.isArray(v) && ['pages', 'ents', 'search'].includes(k)){
      out.push(JSON.stringify(k) + ': [');
      out.push(v.map(x => JSON.stringify(x)).join(',\n'));
      out.push(']' + comma);
    } else out.push(JSON.stringify(k) + ': ' + JSON.stringify(v) + comma);
  });
  out.push('}');
  return out.join('\n') + '\n';
}

export default async (req) => {
  if (req.method !== 'POST') return json(405, {error: 'POST만 받습니다.'});
  const {EDIT_PASSWORD, GITHUB_TOKEN, GITHUB_REPO} = process.env;
  const BRANCH = process.env.GITHUB_BRANCH || 'main';
  if (!EDIT_PASSWORD || !GITHUB_TOKEN || !GITHUB_REPO) return json(500, {error: 'Netlify 환경변수(EDIT_PASSWORD, GITHUB_TOKEN, GITHUB_REPO)가 설정되지 않았습니다.'});
  let body; try { body = await req.json(); } catch { return json(400, {error: '요청을 읽을 수 없습니다.'}); }
  if (!same(body.password || '', EDIT_PASSWORD)){
    await new Promise(r => setTimeout(r, 800));
    return json(401, {error: '비밀번호가 맞지 않습니다.'});
  }
  if (body.action === 'check') return json(200, {ok: true});

  const gh = async (path, opts = {}) => {
    const r = await fetch(`https://api.github.com/repos/${GITHUB_REPO}${path}`, Object.assign({}, opts, {
      headers: Object.assign({Authorization: `Bearer ${GITHUB_TOKEN}`, 'User-Agent': 'myeongmyeong-wiki', 'X-GitHub-Api-Version': '2022-11-28', Accept: 'application/vnd.github+json'}, opts.headers || {})
    }));
    if (!r.ok){ const t = await r.text(); throw new Error(`GitHub ${r.status}: ${t.slice(0, 200)}`); }
    return r;
  };

  try {
    const ref = await (await gh(`/git/ref/heads/${BRANCH}`)).json();
    const head = ref.object.sha;
    const raw = await (await gh(`/contents/${DATA}?ref=${head}`, {headers: {Accept: 'application/vnd.github.raw'}})).text();
    const D = JSON.parse(raw);
    let index = body.index, msg;

    if (body.kind === 'ent'){
      const e = body.ent || {};
      const clean = {n: String(e.n || '').trim(), g: String(e.g || '기타'), d: String(e.d || ''), a: Array.isArray(e.a) ? e.a : [], i: Array.isArray(e.i) ? e.i : [],
        f: Array.isArray(e.f) ? e.f : [], s: String(e.s || ''), imgs: Array.isArray(e.imgs) ? e.imgs : [], w: Array.isArray(e.w) ? e.w : []};
      if (!clean.n) return json(400, {error: '이름이 비어 있습니다.'});
      if (index === -1){
        D.ents.push(Object.assign({m: [], r: [], v: [], vm: null, dm: null}, clean, e.x ? {x: 1} : {}, e.sg ? {sg: String(e.sg)} : {}));
        index = D.ents.length - 1; msg = `새 항목: ${clean.n}`;
      } else {
        const cur = D.ents[index]; if (!cur) return json(404, {error: '항목을 찾지 못했습니다.'});
        Object.assign(cur, clean); if (e.x) cur.x = 1; else delete cur.x;
        if (e.sg) cur.sg = String(e.sg); else delete cur.sg;
        msg = `항목 편집: ${clean.n}`;
      }
    } else if (body.kind === 'page'){
      const p = D.pages[index]; if (!p) return json(404, {error: '문서를 찾지 못했습니다.'});
      const pg = body.page || {};
      p.t = String(pg.t || p.t); p.h = String(pg.h || ''); if (Array.isArray(pg.toc)) p.toc = pg.toc;
      if (Array.isArray(body.search)) D.search = D.search.filter(r => r[0] !== index).concat(body.search.filter(r => r && r[0] === index));
      msg = `문서 편집: ${p.t}`;
    } else return json(400, {error: '알 수 없는 편집 종류입니다.'});

    const tree = [];
    for (const u of (body.uploads || [])){
      if (!/^img\/u[a-z0-9]+\.webp$/.test(u.path || '')) continue;
      const b = await (await gh('/git/blobs', {method: 'POST', body: JSON.stringify({content: u.b64, encoding: 'base64'})})).json();
      tree.push({path: u.path, mode: '100644', type: 'blob', sha: b.sha});
    }
    const blob = await (await gh('/git/blobs', {method: 'POST', body: JSON.stringify({content: dump(D), encoding: 'utf-8'})})).json();
    tree.push({path: DATA, mode: '100644', type: 'blob', sha: blob.sha});
    const commit = await (await gh(`/git/commits/${head}`)).json();
    const t = await (await gh('/git/trees', {method: 'POST', body: JSON.stringify({base_tree: commit.tree.sha, tree})})).json();
    const c = await (await gh('/git/commits', {method: 'POST', body: JSON.stringify({message: msg + ' (위키 편집 모드)', tree: t.sha, parents: [head]})})).json();
    await gh(`/git/refs/heads/${BRANCH}`, {method: 'PATCH', body: JSON.stringify({sha: c.sha})});
    return json(200, {ok: true, index, commit: c.sha});
  } catch (err){
    return json(500, {error: '저장 실패: ' + err.message});
  }
};
