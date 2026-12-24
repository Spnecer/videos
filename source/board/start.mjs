import http from 'node:http';
import { readFile, access } from 'node:fs/promises';
import { execFile } from 'node:child_process';
import { promisify } from 'node:util';
import { fileURLToPath } from 'node:url';
const here = new URL('.', import.meta.url);
let assets = new URL('board/', here);
try {
  await access(assets);
} catch {
  assets = new URL('../../docs/board/', here);
}
const { API, fetchView } = await import(new URL('data.mjs', assets));
const root = new URL(API).pathname;
const run = promisify(execFile);
let cli = 'gh';
if (process.platform === 'win32') {
  const portable = new URL('tools/gh.exe', here);
  try {
    await access(portable);
    cli = fileURLToPath(portable);
  } catch {}
}
const host = '127.0.0.1:48127',
  origin = 'http://' + host;
const types = {
  'index.html': 'text/html',
  'app.js': 'text/javascript',
  'data.mjs': 'text/javascript',
  'style.css': 'text/css',
  'inter.woff2': 'font/woff2',
  'Inter-LICENSE.txt': 'text/plain',
};
async function get(path) {
  const args = [
    'api',
    '--hostname',
    'github.com',
    '--method',
    'GET',
    '--paginate',
    '--slurp',
    '-H',
    'X-GitHub-Api-Version: 2026-03-10',
    root + path,
  ];
  const { stdout } = await run(cli, args, {
    windowsHide: true,
    timeout: 45000,
    maxBuffer: 64000000,
    env: { ...process.env, GH_PROMPT_DISABLED: '1', GH_NO_UPDATE_NOTIFIER: '1' },
  });
  const pages = JSON.parse(stdout);
  if (!Array.isArray(pages) || !pages.every(Array.isArray))
    throw Error('Unexpected GitHub response.');
  return pages.flat();
}
let pending;
const server = http.createServer(async (req, res) => {
  res.setHeader('Cache-Control', 'no-store');
  res.setHeader('X-Content-Type-Options', 'nosniff');
  // Only the dashboard shell may be framed. Data and scripts stay same-origin.
  const embedded = req.url === '/embedded' && req.headers['sec-fetch-dest'] === 'iframe';
  res.setHeader('Cross-Origin-Resource-Policy', embedded ? 'cross-origin' : 'same-origin');
  res.setHeader(
    'Content-Security-Policy',
    "default-src 'self'; base-uri 'none'; form-action 'none'; img-src 'self' data:; frame-ancestors " +
      (embedded ? 'https://spnecer.github.io' : "'none'"),
  );
  const fail = (code) => {
    res.writeHead(code);
    res.end();
  };
  const h = req.headers;
  if (req.method !== 'GET' || h.host !== host || (h.origin && h.origin !== origin))
    return fail(403);
  if (req.url === '/api/view') {
    if (h['sec-fetch-site'] !== 'same-origin' || h['x-board-request'] !== '1') return fail(403);
    try {
      pending ??= fetchView(get).finally(() => {
        pending = null;
      });
      const data = await pending;
      res.writeHead(200, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify(data));
      console.log(new Date().toLocaleTimeString(), 'View 1 updated.');
    } catch (e) {
      const msg = String(e.stderr || '');
      const reason =
        e.code === 'ENOENT'
          ? 'GitHub CLI is missing.'
          : /HTTP 401|auth login|authentication token/i.test(msg)
            ? 'GitHub CLI is signed out. Run Open Board.cmd to sign in.'
            : /HTTP 403|HTTP 404/.test(msg)
              ? 'Check that this GitHub account can open Project 2, View 1 and has read:project access.'
              : 'GitHub could not refresh View 1. Check the connection and your GitHub CLI permissions.';
      console.error(reason);
      res.writeHead(502, { 'Content-Type': 'application/json' });
      res.end(JSON.stringify({ message: reason }));
    }
    return;
  }
  const file = embedded || req.url === '/' ? 'index.html' : req.url.slice(1);
  if (!Object.hasOwn(types, file)) return fail(404);
  try {
    const data = await readFile(new URL(file, assets));
    res.writeHead(200, { 'Content-Type': types[file] });
    res.end(data);
  } catch {
    fail(404);
  }
});
server.on('error', (e) => {
  console.error('Could not start the local dashboard.', e.code);
  process.exitCode = 1;
});
server.listen(48127, '127.0.0.1', () => {
  console.log('Board running at ' + origin + '/. Keep this window open. Press Ctrl+C to stop.');
  if (process.argv.includes('--open') && process.platform === 'win32')
    execFile('explorer.exe', [origin + '/'], () => {});
});
