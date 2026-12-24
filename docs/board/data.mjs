export const BOARD = 'https://github.com/users/Spnecer/projects/2/views/1';
export const API = 'https://api.github.com/users/Spnecer/projectsV2/2';
export const sample = [
  [
    'Add keyboard controls to the player',
    'In progress',
    'player',
    12,
    'Support keyboard navigation while playback continues. Check that the arrow keys stay inside active input controls.',
  ],
  [
    'Check small-screen layout',
    'To do',
    'ui',
    25,
    'Review the controls and the ticket list at phone widths.',
  ],
  [
    'Polish the viewing guide',
    'Done',
    'content',
    60,
    'Group chapters, references and the transcript in one place.',
  ],
  [
    'Document the release steps',
    'To do',
    'docs',
    120,
    'Write a checklist covering the build, preview and live site checks.',
  ],
  [
    'Review the opening sequence',
    'In progress',
    'video',
    180,
    'Check the title transition and caption timing at playback speed.',
  ],
  [
    'Test the chapter menu',
    'Done',
    'test',
    300,
    'Confirm that every chapter starts at the right point.',
  ],
  [
    'Add captions to the preview',
    'Done',
    'video',
    410,
    'Check captions against the recorded dialogue.',
  ],
  [
    'Audit focus order',
    'To do',
    'ui',
    680,
    'Make the keyboard path through search, filters and details predictable.',
  ],
  [
    'Validate model loading',
    'In progress',
    'test',
    900,
    'Test the model with a cold cache and a slow connection.',
  ],
  [
    'Check contrast on the progress chart',
    'Done',
    'ui',
    1500,
    'Pair each color with a readable status label.',
  ],
  [
    'Write a shortcut reference',
    'To do',
    'docs',
    2750,
    'List the controls for playback and camera movement.',
  ],
  [
    'Prepare cover art',
    'Done',
    'content',
    4300,
    'Export a lightweight preview image for the film.',
  ],
].map(([title, status, label, min, body], i) => ({
  title,
  status,
  labels: [label],
  number: 148 - i,
  body,
  updated: Date.now() - min * 60000,
  extra: [],
}));
const text = (x) =>
  x == null
    ? ''
    : Array.isArray(x)
      ? x.map(text).filter(Boolean).join(', ')
      : typeof x === 'object'
        ? text(x.raw ?? x.name ?? x.login ?? x.title ?? x.label ?? x.value)
        : String(x).trim();
const list = (x) =>
  (Array.isArray(x) ? x : String(x ?? '').split(/[,;]/)).map(text).filter(Boolean);
export function linkFor(s) {
  try {
    const u = new URL(s);
    if (
      u.origin === 'https://github.com' &&
      !u.username &&
      !u.password &&
      /^\/[\w.-]+\/[\w.-]+\/(issues|pull)\/\d+\/?$/.test(u.pathname)
    )
      return u.origin + u.pathname;
  } catch {}
  return '';
}
export function normalize(row) {
  const c = row.content || {},
    f = Object.fromEntries((row.fields || []).map((a) => [text(a.name).toLowerCase(), a.value])),
    t = f.title || {};
  const title = text(c.title) || text(t);
  if (!title) return null;
  const link = linkFor(c.html_url) || linkFor(t.url);
  const n = Number(c.number ?? t.number ?? link.split('/').pop());
  const state = text(c.state || t.state);
  const status =
    text(f.status) ||
    (state.toLowerCase() === 'closed'
      ? 'Closed'
      : state.toLowerCase() === 'open'
        ? 'Open'
        : 'No status');
  const extra = (row.fields || [])
    .filter((a) => !['status', 'title', 'labels'].includes(text(a.name).toLowerCase()))
    .map((a) => [text(a.name), text(a.value)])
    .filter((a) => a[1]);
  return {
    title,
    status,
    labels: list(f.labels ?? c.labels),
    number: Number.isSafeInteger(n) && n > 0 ? n : null,
    updated: Date.parse(row.updated_at || c.updated_at) || 0,
    link,
    body: text(c.body).slice(0, 6000),
    extra,
    itemId: /^\d+$/.test(row.id) ? String(row.id) : '',
  };
}
export function parseExport(s) {
  if (s.trimStart().startsWith('[')) {
    const rows = JSON.parse(s);
    return rows
      .filter((r) => !r.archived_at)
      .map(normalize)
      .filter(Boolean);
  }
  const rows = [];
  let line = [],
    word = '',
    quoted = false;
  for (let i = 0; i <= s.length; i++) {
    const c = s[i] ?? '\n';
    if (c === '"' && (quoted || !word)) {
      if (quoted && s[i + 1] === '"') {
        word += '"';
        i++;
      } else quoted = !quoted;
    } else if (!quoted && (c === '\t' || c === '\n' || c === '\r')) {
      line.push(word.trim());
      word = '';
      if (c !== '\t') {
        if (line.some(Boolean)) rows.push(line);
        line = [];
        if (c === '\r' && s[i + 1] === '\n') i++;
      }
    } else word += c;
  }
  if (quoted || !rows.length) throw Error('Check the exported file.');
  const headers = rows.shift().map((x) => x.toLowerCase().trim());
  if (!headers.includes('title')) throw Error('The TSV needs a Title column.');
  return rows
    .map((a) => {
      const record = Object.fromEntries(headers.map((h, i) => [h, a[i] || '']));
      const fields = headers
        .map((name, i) => ({ name, value: a[i] }))
        .filter((f) => !['url', 'issue url', 'body', 'updated', 'updated at'].includes(f.name));
      return normalize({
        content: {
          title: record.title,
          html_url: record.url || record['issue url'],
          number: record.number?.replace(/^#/, ''),
          body: record.body,
        },
        fields,
        updated_at: record.updated || record['updated at'],
      });
    })
    .filter(Boolean);
}
export function tone(s) {
  if (/^(done|closed|complete|completed|resolved|finished|merged)$/i.test(s)) return 'done';
  if (/^(to[ -]?do|backlog|open|ready|not started|no status)$/i.test(s)) return 'todo';
  if (/progress|ongoing|doing|active|started|working|review/i.test(s)) return 'doing';
  return 'other';
}
export function formatFilter(q, status, label) {
  return [
    q.trim(),
    status && 'status:"' + status.replace(/"/g, '') + '"',
    label && 'label:"' + label.replace(/"/g, '') + '"',
  ]
    .filter(Boolean)
    .join(' ');
}
export async function fetchView(get) {
  const fields = await get('/fields?per_page=100');
  const ids = fields
    .filter((x) =>
      [
        'status',
        'labels',
        'title',
        'priority',
        'assignees',
        'iteration',
        'repository',
        'milestone',
        'due date',
        'size',
        'estimate',
      ].includes(text(x.name).toLowerCase()),
    )
    .map((f) => String(f.id))
    .filter((i) => /^\d+$/.test(i));
  const path = '/views/1/items?per_page=100' + (ids.length ? '&fields=' + ids.join(',') : '');
  const items = await get(path);
  if (!Array.isArray(items)) throw Error('Unexpected GitHub response.');
  return items
    .filter((r) => !r.archived_at)
    .map(normalize)
    .filter(Boolean);
}
