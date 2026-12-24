import {
  BOARD,
  API,
  sample,
  parseExport,
  tone,
  formatFilter,
  fetchView,
  linkFor,
} from './data.mjs';
const $ = (id) => document.getElementById(id);
function el(tag, cls = '', str = '') {
  const e = document.createElement(tag);
  e.className = cls;
  e.textContent = str;
  return e;
}
function button(str, action, cls = '') {
  const b = el('button', cls, str);
  b.onclick = action;
  return b;
}
function anchor(str, url, cls = 'btn') {
  let a = el('a', cls, str);
  a.href = url;
  a.target = '_blank';
  a.rel = 'noopener noreferrer';
  return a;
}
const local = location.hostname === '127.0.0.1' && location.port === '48127';
let tickets = [],
  source = '',
  checked = 0,
  refreshing = false,
  limit = 50,
  order = -1,
  epoch = 0,
  fail = '';
const search = $('query'),
  status = $('status'),
  label = $('label'),
  modal = $('modal'),
  detail = $('detail');
function show(name, title) {
  $('eyebrow').textContent = name;
  detail.replaceChildren(el('h2', '', title));
  if (!modal.open) modal.showModal();
  modal.scrollTop = 0;
}
$('close').onclick = () => modal.close();
modal.onclick = (e) => {
  if (e.target === modal) {
    const r = modal.getBoundingClientRect();
    if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom)
      modal.close();
  }
};
function relative(date) {
  if (!date) return '—';
  let t = Math.max(0, (Date.now() - date) / 60000);
  return t < 1
    ? 'Just now'
    : t < 60
      ? Math.floor(t) + ' min ago'
      : t < 1440
        ? Math.floor(t / 60) + ' hr ago'
        : t < 43200
          ? Math.floor(t / 1440) + ' d ago'
          : new Date(date).toLocaleDateString(undefined, {
              month: 'short',
              day: 'numeric',
              year: 'numeric',
            });
}
function badge(s) {
  const a = el('span', 'status ' + tone(s));
  a.append(el('i', 'state'), el('span', 'chip', s));
  return a;
}
function tags(labels, all = false) {
  const wrap = el('span', 'tags');
  for (const l of labels.slice(0, all ? labels.length : 1)) {
    const color = ['ui', 'test'].includes(l) ? 'peach' : ['docs'].includes(l) ? '' : 'violet';
    wrap.append(el('span', 'tag ' + color, l));
  }
  if (labels.length > 1 && !all) wrap.append(el('small', '', '+' + (labels.length - 1)));
  wrap.title = labels.join(', ');
  if (!labels.length) wrap.textContent = '—';
  return wrap;
}
function openTicket(t) {
  const demo = source === 'Demo data';
  show(
    (demo ? 'Sample ticket' : t.link ? t.link.split('/').slice(3, 5).join('/') : 'Board ticket') +
      (t.number ? '  #' + t.number : ''),
    t.title,
  );
  const group = el('div', 'actions');
  group.append(badge(t.status));
  if (t.labels.length) group.append(tags(t.labels, true));
  detail.append(group);
  if (t.body) detail.append(el('p', '', t.body));
  if (t.updated) detail.append(el('p', '', 'Updated ' + new Date(t.updated).toLocaleString()));
  const facts = el('dl');
  for (const [k, v] of t.extra || []) facts.append(el('dt', '', k), el('dd', '', v));
  detail.append(facts);
  const actions = el('div', 'actions');
  if (!demo && linkFor(t.link))
    actions.append(anchor('Open on GitHub ↗', linkFor(t.link), 'btn primary'));
  if (!demo && t.itemId)
    actions.append(anchor('View on board ↗', BOARD + '?pane=issue&itemId=' + t.itemId));
  if (!demo && !t.link && !t.itemId)
    actions.append(
      anchor('Find on board ↗', BOARD + '?filterQuery=' + encodeURIComponent(t.title)),
    );
  if (demo) actions.append(anchor('Open real board ↗', BOARD));
  actions.append(
    button('Filter by status', () => {
      modal.close();
      status.value = t.status;
      render();
    }),
  );
  detail.append(actions);
}
const states = () =>
  Array.from(new Set(tickets.map((t) => t.status))).sort(
    (a, b) =>
      ['todo', 'doing', 'other', 'done'].indexOf(tone(a)) -
      ['todo', 'doing', 'other', 'done'].indexOf(tone(b)),
  );
function options(select, title, vals) {
  let old = select.value;
  select.replaceChildren(new Option(title, ''), ...vals.map((v) => new Option(v, v)));
  if (vals.includes(old)) select.value = old;
}
function progress() {
  const done = tickets.filter((t) => tone(t.status) === 'done').length,
    n = tickets.length;
  $('percent').textContent = n ? Math.round((done / n) * 100) + '%' : '—';
  $('total').textContent = done + ' of ' + n + ' tickets complete';
  $('bar').replaceChildren();
  $('legend').replaceChildren();
  for (const s of states()) {
    let count = tickets.filter((t) => t.status === s).length;
    function choose() {
      status.value = status.value === s ? '' : s;
      render();
    }
    const part = button('', choose, 'seg ' + tone(s));
    part.style.flexGrow = String(count);
    part.title = s + ' · ' + count;
    part.setAttribute('aria-label', 'Filter by ' + s);
    $('bar').append(part);
    let key = button('', choose);
    key.append(
      el('i', 'dot ' + tone(s)),
      document.createTextNode(s + ' ' + count),
      el('span', '', '(' + Math.round((count / n) * 100) + '%)'),
    );
    key.dataset.value = s;
    $('legend').append(key);
  }
}
function clear() {
  search.value = '';
  status.value = '';
  label.value = '';
  render();
}
function render(reset = true) {
  if (reset) limit = 50;
  const q = search.value.toLowerCase().trim(),
    st = status.value,
    l = label.value;
  const subset = tickets.filter(
    (t) =>
      (!q ||
        [t.title, '#' + t.number, t.status, ...t.labels, t.link, ...(t.extra || []).flat()]
          .join(' ')
          .toLowerCase()
          .includes(q)) &&
      (!st || t.status === st) &&
      (!l || t.labels.includes(l)),
  );
  subset.sort((a, b) => order * (a.updated - b.updated));
  const f = formatFilter(search.value, st, l);
  $('board').href = BOARD + (f ? '?filterQuery=' + encodeURIComponent(f) : '');
  $('board').title = f ? 'Open GitHub with current filters' : 'Open GitHub project 2, view 1';
  $('count').textContent = subset.length;
  $('active').hidden = !f;
  $('active').firstElementChild.textContent =
    subset.length +
    ' of ' +
    tickets.length +
    (source === 'Demo data'
      ? ' sample tickets · Open board applies these filters on GitHub'
      : ' tickets · Open board applies these filters on GitHub');
  for (const key of $('legend').children)
    key.setAttribute('aria-pressed', String(st === key.dataset.value));
  $('rows').replaceChildren();
  for (const t of subset.slice(0, limit)) {
    const row = button('', () => openTicket(t), 'ticket grid');
    let title = el('span', 'title');
    title.append(el('i', 'issue'));
    if (t.number) title.append(el('span', 'num', '#' + t.number));
    title.append(el('strong', '', t.title));
    title.title = t.title;
    let time = el('time', '', relative(t.updated));
    if (t.updated) time.title = new Date(t.updated).toLocaleString();
    row.append(title, badge(t.status), tags(t.labels), time, el('i', 'chev'));
    $('rows').append(row);
  }
  if (!subset.length) {
    const d = el('div', 'empty', f ? 'No matching tickets.' : 'No visible tickets in this view.');
    if (f) d.append(button('Clear filters', clear, 'link'));
    $('rows').append(d);
  }
  $('more').hidden = subset.length <= limit;
  $('sort').lastElementChild.textContent = order < 0 ? '↓' : '↑';
  $('stamp').textContent =
    source === 'Demo data'
      ? 'Sample tickets only. Connect the board to see your own work.'
      : (source === 'Local file' ? 'Imported ' : 'Last synced ') +
        new Date(checked).toLocaleTimeString() +
        (source === 'Local file' ? ' · File stays in this tab' : ' · Refreshes every two minutes');
}
function apply(rows, kind) {
  if (source && source !== kind) {
    search.value = '';
    status.value = '';
    label.value = '';
    if (modal.open) modal.close();
  }
  $('gate').hidden = true;
  tickets = rows;
  source = kind;
  checked = Date.now();
  $('mode').textContent = kind;
  $('mode').className = kind === 'Live board' ? 'live' : '';
  $('connect').textContent = kind === 'Demo data' ? 'Connect board' : 'Data source';
  options(status, 'Status', states());
  options(label, 'Label', [...new Set(tickets.flatMap((t) => t.labels))].sort());
  progress();
  render(false);
}
function notice(msg) {
  $('notice').hidden = !msg;
  $('notice').textContent = msg;
}
const helper = 'http://127.0.0.1:48127';
const pages = 'https://spnecer.github.io';
const framed = local && location.pathname === '/embedded' && window !== parent;
let viewer;
function disconnected() {
  $('gate').hidden = false;
  $('mode').textContent = 'Disconnected';
  $('connect').textContent = 'Data source';
  $('gate-title').textContent = local ? 'Check your GitHub connection' : 'Connect to View 1';
  $('gate-info').textContent = local
    ? fail + ' Once you have access, select Refresh to try again.'
    : fail +
      ' Start Open Board.cmd on this computer and sign in with GitHub CLI. Then select Connect live to display your tickets here. You can also import a GitHub export or try the demo.';
  $('pair').hidden = local;
}
function pair() {
  if (local || viewer) return;
  if (modal.open) modal.close();
  $('pair').disabled = true;
  $('pair').textContent = 'Connecting…';
  $('gate-info').textContent =
    'Looking for the local dashboard. If your browser asks, allow local access for this connection.';
  const frame = el('iframe');
  frame.id = 'private-view';
  frame.allow = 'loopback-network';
  frame.title = 'Project 2 · View 1 on this computer';
  frame.hidden = true;
  viewer = frame;
  function cleanup() {
    clearTimeout(timer);
    window.removeEventListener('message', ready);
    $('pair').disabled = false;
    $('pair').textContent = 'Connect live';
  }
  function ready(e) {
    if (e.origin !== helper || e.source !== frame.contentWindow || e.data !== 'view-1-ready')
      return;
    cleanup();
    if (modal.open) modal.close();
    frame.hidden = false;
    frame.focus();
  }
  const timer = setTimeout(() => {
    cleanup();
    frame.remove();
    viewer = undefined;
    $('direct').hidden = false;
    $('gate-info').textContent =
      'The local dashboard did not respond. Run Open Board.cmd and keep its window open, then try again. If your browser blocks local connections, choose Open locally.';
    if ($('gate').hidden) notice($('gate-info').textContent);
  }, 9000);
  window.addEventListener('message', ready);
  frame.src = helper + '/embedded';
  document.body.append(frame);
}
if (!local)
  window.addEventListener('message', (e) => {
    if (
      viewer &&
      e.origin === helper &&
      e.source === viewer.contentWindow &&
      e.data === 'close-view'
    ) {
      viewer.remove();
      viewer = undefined;
      if (location.hash === '#live') history.replaceState(null, '', location.pathname);
      if (!source) disconnected();
      $('connect').focus();
    }
  });
$('pair').onclick = pair;
$('demo').onclick = () => {
  epoch++;
  notice('');
  apply(sample, 'Demo data');
};
$('import').onclick = () => {
  connect();
  detail.querySelector('input').click();
};
async function publicGet(path) {
  const u = new URL(API + path),
    all = [];
  for (let n = 0; n < 100; n++) {
    const r = await fetch(u, {
      cache: 'no-store',
      credentials: 'omit',
      referrerPolicy: 'no-referrer',
      signal: AbortSignal.timeout(15000),
      headers: { Accept: 'application/vnd.github+json', 'X-GitHub-Api-Version': '2026-03-10' },
    });
    if (!r.ok)
      throw Error(
        [401, 403, 404].includes(r.status)
          ? 'GitHub requires access for this project (HTTP ' + r.status + ').'
          : 'GitHub returned HTTP ' + r.status + '.',
      );
    all.push(...(await r.json()));
    const next = r.headers.get('Link')?.match(/<([^>]+)>;\s*rel="next"/)?.[1];
    if (!next) return all;
    const cursor = new URL(next).searchParams.get('after');
    if (!cursor || cursor === u.searchParams.get('after')) throw Error('Missing GitHub cursor.');
    u.searchParams.set('after', cursor);
  }
  throw Error('This view exceeds 10,000 rows.');
}
async function loadFile(f) {
  if (!f || f.size > 30000000) throw Error('Choose a TSV or JSON file below 30 MB.');
  const data = parseExport(await f.text());
  if (!data.length) throw Error('No readable rows were found. Include a Title column.');
  epoch++;
  apply(data, 'Local file');
  notice('');
  modal.close();
}
async function refresh(manual = true) {
  if (refreshing) return;
  if (source === 'Local file') {
    if (!manual) return;
    connect();
    return;
  }
  refreshing = true;
  $('refresh').disabled = true;
  const id = ++epoch;
  try {
    let data;
    if (local) {
      const r = await fetch('/api/view', {
        headers: { 'X-Board-Request': '1' },
        cache: 'no-store',
        signal: AbortSignal.timeout(60000),
      });
      if (!r.ok) {
        const error = await r.json().catch(() => ({}));
        throw Error(error.message || 'Local GitHub access failed. Check the helper window.');
      }
      data = await r.json();
    } else
      data = await fetchView(async (path) => {
        try {
          return await publicGet(path);
        } catch (err) {
          if (path.startsWith('/fields?') && err.message.includes('HTTP 404')) return [];
          throw err;
        }
      });
    if (id !== epoch) return;
    fail = '';
    notice('');
    apply(data, 'Live board');
  } catch (e) {
    if (id !== epoch) return;
    fail = e.message;
    if (!source) {
      disconnected();
      return;
    }
    if (source === 'Live board') {
      $('mode').className = '';
      $('mode').textContent = 'Last known data';
      notice('Update failed. Showing the previous successful sync. ' + fail);
    } else if (manual || local)
      notice(fail + ' Showing sample tickets. Choose Connect board for private access.');
  } finally {
    refreshing = false;
    $('refresh').disabled = false;
  }
}
function connect() {
  show('GitHub Projects  /  View 1', 'Connect board');
  detail.append(
    el(
      'p',
      '',
      source === 'Live board'
        ? 'Reading saved view 1. Refresh checks for changes every two minutes while the tab is visible.'
        : source === 'Local file'
          ? 'This snapshot stays in memory. Load a newer export to replace it.'
          : (fail || 'No live data yet.') +
            (source === 'Demo data' ? ' The examples are fictional.' : ''),
    ),
  );
  detail.append(
    el('h3', '', 'Import a snapshot'),
    el(
      'p',
      '',
      'In GitHub, open the menu beside the view name and choose Export view. Select the TSV here. Your file stays in this tab.',
    ),
  );
  const input = el('input');
  input.type = 'file';
  input.accept = '.tsv,.json,.txt';
  input.setAttribute('aria-label', 'Choose a board export');
  const err = el('p');
  err.setAttribute('role', 'alert');
  input.onchange = () => loadFile(input.files[0]).catch((e) => (err.textContent = e.message));
  detail.append(
    input,
    err,
    el('h3', '', 'Live private access'),
    el(
      'p',
      '',
      local
        ? 'This local copy uses GitHub CLI. Your sign-in stays on the computer.'
        : 'Run the local helper with GitHub CLI to refresh private tickets. The public page never asks for a token.',
    ),
  );
  const actions = el('div', 'actions');
  if (!local) actions.append(button('Connect live', pair, 'primary'));
  if (framed) actions.append(button('Disconnect', () => parent.postMessage('close-view', pages)));
  actions.append(anchor('Open board ↗', BOARD));
  if (!local)
    actions.append(
      anchor('Setup guide ↗', 'https://github.com/Spnecer/videos/tree/main/source/board'),
    );
  if (source === 'Local file')
    actions.append(
      button('Disconnect file', () => {
        modal.close();
        source = '';
        disconnected();
        refresh();
      }),
    );
  detail.append(actions);
}
$('connect').onclick = connect;
$('refresh').onclick = () => refresh();
$('clear').onclick = clear;
$('more').onclick = () => {
  limit += 50;
  render(false);
};
$('sort').onclick = () => {
  order *= -1;
  render();
};
search.oninput = status.onchange = label.onchange = () => render();
if (framed) parent.postMessage('view-1-ready', pages);
if (!local && location.hash === '#live') {
  disconnected();
  pair();
} else refresh(false);
setInterval(() => {
  if (!document.hidden && source === 'Live board') refresh(false);
}, 120000);
document.addEventListener('visibilitychange', () => {
  if (!document.hidden && source === 'Live board' && Date.now() - checked >= 120000) refresh(false);
});

