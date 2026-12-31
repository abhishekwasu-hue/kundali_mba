'use strict';
// The admin web app. Data is written with textContent only; roles are decided by the server on every request.
const API = '/api/v1';
let S = {}, me = null, step = 'email', address = '', grievanceFrom = 0, payoutFrom = 0, payoutStatus = '';
const $ = (id) => document.getElementById(id);
const t = (key) => S['adm_' + key] || key;
const kept = (k, v) => v === undefined ? sessionStorage.getItem(k) : v === null ? sessionStorage.removeItem(k) : sessionStorage.setItem(k, v);

function el(tag, attrs, ...children) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (k.startsWith('on')) node.addEventListener(k.slice(2), v); else if (v !== undefined && v !== false) node.setAttribute(k, v);
  }
  node.append(...children.filter((c) => c !== null && c !== undefined));
  return node;
}
const button = (label, fn) => el('button', {type: 'button', onclick: () => guard(fn)}, t(label));
const say = (text) => { $('msg').textContent = text || ''; };
async function guard(fn) {
  say('');
  try { await fn(); } catch (e) { say(S['adm_e_' + e.message] || t('failed') + ' (' + e.message + ')'); }
}

async function api(method, path, body, once) {
  const headers = {};
  if (body !== undefined) headers['content-type'] = 'application/json';
  if (kept('token')) headers.authorization = 'Bearer ' + kept('token');
  if (kept('second')) headers['x-admin-session'] = kept('second');
  if (once) headers['idempotency-key'] = crypto.randomUUID ? crypto.randomUUID() : String(Date.now()) + Math.random();
  const reply = await fetch(API + path, {method, headers, body: body === undefined ? undefined : JSON.stringify(body)});
  if (!reply.ok) {
    const detail = await reply.json().then((j) => j.detail, () => null);
    if (reply.status === 401 || detail === 'secondStepNeeded') { signOut(); }
    throw new Error(typeof detail === 'string' ? detail : String(reply.status));
  }
  if ((reply.headers.get('content-type') || '').startsWith('text/csv')) return reply.text();
  if ((reply.headers.get('content-type') || '').includes('spreadsheetml')) return reply.blob();
  if ((reply.headers.get('content-disposition') || '').startsWith('attachment')) return reply.blob();
  return reply.status === 204 ? {} : reply.json();
}
const get = (path) => api('GET', path);
const post = (path, body, once) => api('POST', path, body, once);
const put = (path, body) => api('PUT', path, body);

/* A form in a dialog. fields: [name, type, options]; resolves with the values, or null when closed. */
function ask(title, fields, about) {
  return new Promise((done) => {
    const dialog = $('dialog'), inputs = {};
    const form = el('form', {method: 'dialog'}, el('h2', {}, t(title)), about ? el('p', {}, about) : '');
    for (const [name, type, extra, label] of fields) {
      let input;
      if (type === 'select') input = el('select', {}, ...extra.map((o) => Array.isArray(o) ? el('option', {value: o[0]}, o[1]) : el('option', {value: o}, t(name === 'source' && o === 'email' ? 'email_source' : o))));
      else if (type === 'textarea') input = el('textarea', {rows: 4});
      else input = el('input', {type: type || 'text'});
      if (extra !== undefined && type !== 'select') input.value = extra;
      inputs[name] = input;
      form.append(el('label', {}, label || t('f_' + name), input));
    }
    form.append(el('div', {class: 'bar'}, el('button', {value: 'ok'}, t('ok')), el('button', {value: 'no', formnovalidate: ''}, t('cancel'))));
    dialog.replaceChildren(form);
    dialog.onclose = () => done(dialog.returnValue === 'ok' ? Object.fromEntries(Object.entries(inputs).map(([k, i]) => [k, i.value])) : null);
    dialog.returnValue = '';
    dialog.showModal();
  });
}
function show(title, value) {
  const dialog = $('dialog');
  dialog.onclose = null;
  dialog.replaceChildren(el('h2', {}, t(title)), el('pre', {}, typeof value === 'string' ? value : JSON.stringify(value, null, 2)),
    el('button', {type: 'button', onclick: () => dialog.close()}, t('close')));
  dialog.showModal();
}

function cell(key, value) {
  if (value === null || value === undefined || value === '') return '—';
  if (key.endsWith('_paise')) return '₹' + (value / 100).toFixed(2);
  if (typeof value === 'boolean') return t(value ? 'yes' : 'no');
  if (key === 'status' && S['adm_s_' + value]) return t('s_' + value);
  if (key === 'kind' && S['adm_v_' + value]) return t('v_' + value);
  if (key === 'offers') return String(value).split(', ').map((v) => S['adm_v_' + v] ? t('v_' + v) : v).join(', ');
  if (/(^at|_at|_by|_after)$/.test(key) && /^\d{4}-/.test(value)) return new Date(value).toLocaleString();
  return typeof value === 'object' ? JSON.stringify(value) : String(value);
}
function table(items, actions) {
  if (!items.length) return el('p', {}, t('none'));
  const keys = Object.keys(items[0]).filter((k) => k !== 'messages');
  return el('div', {class: 'wrap'}, el('table', {},
    el('thead', {}, el('tr', {}, ...keys.map((k) => el('th', {}, t('f_' + k))), actions ? el('th', {}) : null)),
    el('tbody', {}, ...items.map((item) => el('tr', {},
      ...keys.map((k) => el('td', {'data-label': t('f_' + k), class: k.endsWith('_paise') ? 'num' : ''}, cell(k, item[k]))),
      actions ? el('td', {'data-label': ''}, el('div', {class: 'bar'}, ...actions(item).filter(Boolean).map(([label, fn]) => button(label, fn)))) : null)))));
}
const section = (title, ...content) => [el('h2', {}, t(title)), ...content];
const can = (p) => me.permissions.includes(p);
/* A list the server pages: the first page, then a button for the older rows. */
async function pages(path, actions, loaded) {
  const out = el('div'), items = [];
  let cursor = '';
  const more = async () => {
    const page = await get(path + (cursor ? (path.includes('?') ? '&' : '?') + 'cursor=' + encodeURIComponent(cursor) : ''));
    items.push(...page.items);
    cursor = page.next_cursor;
    out.replaceChildren(table(items, actions), cursor ? el('div', {class: 'bar'}, button('more', more)) : '');
    if (loaded) loaded(page);
  };
  await more();
  return out;
}
const reason = (title) => ask(title, [['reason']]);
/* Ask, send, say "done", and draw the page again. */
async function act(title, fields, send, about) {
  const values = await ask(title, fields, about);
  if (!values) return;
  await send(values);
  await route();
  say(t('done'));
}

/* One number field for each criterion of the rubric. */
async function testReview(a, url) {
  const {rubric} = await get('/admin/astrologers/' + a.id);
  const names = Object.keys(rubric.criteria);
  await act('test_review', [...names.map((k) => ['score_' + k, 'number', '', `${k} (0-${rubric.criteria[k]})`]), ['note']],
    (v) => post(url, {scores: Object.fromEntries(names.filter((k) => v['score_' + k] !== '').map((k) => [k, Number(v['score_' + k])])), note: v.note}));
}

const PAGES = {
  dashboard: ['stats.view', async () => {
    const d = await get('/admin/dashboard');
    return [el('div', {class: 'cards'}, ...Object.entries(d).map(([k, v]) => el('div', {class: 'card'}, t('d_' + k), el('b', {}, cell(k, v)))))];
  }],
  users: ['users.view', async () => {
    const q = el('input', {placeholder: t('search_hint'), 'aria-label': t('search')});
    const out = el('div');
    const find = async () => {
      const {items} = await get('/admin/users?q=' + encodeURIComponent(q.value));
      out.replaceChildren(table(items, (u) => [
        ['view', async () => show('view', await get('/admin/users/' + u.id))],
        can('users.support') && ['sign_out', () => act('sign_out', [['reason']], (v) => post(`/admin/users/${u.id}/sign-out`, v))],
        can('users.support') && ['export', () => act('export', [['reason']], (v) => post(`/admin/users/${u.id}/export`, v))],
        can('users.support') && !u.delete_after && ['delete', () => act('delete', [['reason']], (v) => post(`/admin/users/${u.id}/delete`, v))],
        can('users.support') && u.by_staff && u.delete_after && ['delete_cancel', () => act('delete_cancel', [['reason']], (v) => post(`/admin/users/${u.id}/delete/cancel`, v))],
        can('roles.grant') && ['roles', () => act('roles', [['role', 'select', ['support', 'moderator', 'finance', 'admin']], ['grant', 'select', ['yes', 'no']], ['reason']],
          (v) => put(`/admin/users/${u.id}/roles`, {role: v.role, grant: v.grant === 'yes', reason: v.reason}))],
        can('updates.view') && ['send_history', async () => {
          const list = await pages(`/admin/updates/users/${u.id}/sends`);
          const dialog = $('dialog');
          dialog.onclose = null;
          dialog.replaceChildren(el('h2', {}, t('send_history')), list, el('button', {type: 'button', onclick: () => dialog.close()}, t('close')));
          dialog.showModal();
        }],
        can('roles.grant') && ['reset_step', () => act('reset_step', [['reason']], (v) => post(`/admin/users/${u.id}/second-step-reset`, v))],
      ]));
    };
    await find();
    const parts = [el('div', {class: 'bar'}, q, button('search', find)), out];
    if (can('users.support')) {
      const r = await get('/admin/requests');
      parts.push(...section('deletions', table(r.deletions)), ...section('exports', table(r.exports)));
    }
    return parts;
  }],
  astrologers: ['astrologers.manage', async () => {
    const {items} = await get('/admin/astrologers');
    const url = (a, tail) => `/admin/astrologers/${a.id}/${tail}`;
    return [table(items, (a) => [
      ['view', async () => show('view', await get('/admin/astrologers/' + a.id))],
      a.status === 'test' && ['test_review', () => testReview(a, url(a, 'test-review'))],
      a.status === 'interview' && ['interview', () => act('interview', [['time', 'datetime-local']], (v) => post(url(a, 'interview'), {at: new Date(v.time).toISOString()}))],
      ['decision', () => act('decision', [['action', 'select', ['approve', 'reject', 'suspend', 'reinstate']], ['reason']], (v) => post(url(a, 'decision'), v))],
      ['ai_label', () => act('ai_label', [['is_ai', 'select', ['no', 'yes']]], (v) => put(url(a, 'ai'), {is_ai: v.is_ai === 'yes'}))],
      can('money.config') && ['commission', () => act('commission', [['commission_bps', 'number']], (v) => put(url(a, 'commission'), {commission_bps: v.commission_bps === '' ? null : Number(v.commission_bps)}))],
      can('money.payout') && ['settlement', () => act('settlement', [['action', 'select', ['pay', 'hold']], ['reason']], (v) => post(url(a, 'settlement'), v, true))],
    ])];
  }],
  money: ['money.view', async () => {
    const rec = await get('/admin/reconciliation');
    const today = new Date().toISOString().slice(0, 10);
    const from = el('input', {type: 'date', value: today.slice(0, 8) + '01', 'aria-label': t('f_start')});
    const to = el('input', {type: 'date', value: today, 'aria-label': t('f_end')});
    const csv = async () => {
      const text = await get(`/admin/money/tax.csv?start=${from.value}&end=${to.value}`);
      el('a', {href: URL.createObjectURL(new Blob([text], {type: 'text/csv'})), download: 'tax.csv'}).click();
    };
    const user = el('input', {placeholder: t('f_user_id'), 'aria-label': t('f_user_id')});
    const refund = can('money.refund');
    return [
      el('div', {class: 'bar'}, user, button('ledger', async () => {
        let balance = {};
        const list = await pages('/admin/money/ledger?user_id=' + encodeURIComponent(user.value), null,
          (page) => { balance = {balance_paise: page.balance_paise, ledger_sum_paise: page.ledger_sum_paise}; });
        const dialog = $('dialog');
        dialog.onclose = null;
        dialog.replaceChildren(el('h2', {}, t('ledger')), table([balance]), list, el('button', {type: 'button', onclick: () => dialog.close()}, t('close')));
        dialog.showModal();
      })),
      el('div', {class: 'bar'}, from, to, button('tax_csv', csv)),
      ...section('refunds', await pages('/admin/money/refunds', (x) => refund && x.status === 'pending' ? [
        ['retry', async () => { await post(`/admin/refunds/${x.id}/retry`, undefined, true); await route(); }],
        ['close_refund', () => act('close_refund', [['outcome', 'select', ['paid_outside', 'not_made']], ['reference'], ['reason']], (v) => post(`/admin/refunds/${x.id}/close`, v, true))],
      ] : [])),
      ...section('payments', await pages('/admin/money/payments', (x) => refund ? [
        ['refund', () => act('refund', [['rupees', 'number'], ['reason']], (v) => post('/admin/refunds', {payment_id: x.id, amount_paise: Math.round(Number(v.rupees) * 100), reason: v.reason}, true))],
      ] : [])),
      ...section('invoices', await pages('/admin/money/invoices')),
      ...section('reconciliation', table(rec.alerts)),
    ];
  }],
  payouts: ['money.payout', async () => {
    const [{items, total}, accounts] = await Promise.all([
      get(`/admin/payouts?offset=${payoutFrom}${payoutStatus ? '&status=' + payoutStatus : ''}`), get('/admin/bank-accounts')]);
    const go = (path) => async () => { await post(path, undefined, true); await route(); };
    const download = (path, once) => async () => {
      try {
        const file = await api('POST', path, undefined, once);
        el('a', {href: URL.createObjectURL(file), download: 'bank-payouts.xlsx'}).click();
      } finally {
        await route().catch(() => {});
      }
    };
    const look = (a) => async () => {
      const d = await get('/admin/bank-accounts/' + a.astrologer_id);
      const {version, ...details} = d;
      show('bank_view', details);
      // what is verified is what was looked at
      if (d.kyc_status !== 'verified') $('dialog').append(button('verify', async () => {
        $('dialog').close();
        await post(`/admin/bank-accounts/${a.astrologer_id}/verify`, {version});
        await route();
      }));
    };
    const filter = el('select', {'aria-label': t('f_status')}, ...['', 'pending', 'processing', 'paid', 'failed', 'reversed', 'held']
      .map((v) => el('option', {value: v}, v || t('all'))));
    filter.value = payoutStatus;
    filter.addEventListener('change', () => guard(async () => { payoutStatus = filter.value; payoutFrom = 0; await route(); }));
    const turn = (by) => async () => { payoutFrom += by; await route(); };
    const bank = (p) => {
      // which transfer this is, repeated in every dialog
      const about = `${p.name} · ${p.account} · ${cell('net_paise', p.net_paise)}`;
      const ask = (label, fields, path, more) => [label, () => act(label, fields, (v) => post(`/admin/payouts/${p.id}/${path}`, {...v, ...more}, true), about)];
      return [
        ['processing', 'failed'].includes(p.status) && ask('mark_paid', [['reference']], 'paid'),
        p.status === 'processing' && ask('bank_failed', [['reason']], 'failed'),
        p.status === 'paid' && p.utr && ask('correct_utr', [['reference'], ['reason']], 'correct'),
        p.status === 'paid' && p.utr && ask('not_paid', [['reason']], 'correct', {reference: ''}),
        p.status === 'paid' && ask('returned', [['return_reference']], 'reverse'),
        ['pending', 'held'].includes(p.status) && ['reverse', go(`/admin/payouts/${p.id}/reverse`)],
      ];
    };
    return [el('div', {class: 'bar'}, button('payout_run', go('/admin/payouts/run')),
      accounts.enabled ? button('bank_export', download('/admin/payouts/bank-export', true)) : null,
      button('bank_again', download('/admin/payouts/bank-export/again')), filter),
    el('p', {}, t('bank_note')),
    table(items, (p) => p.method === 'bank' ? bank(p)
      : [['release', go(`/admin/payouts/${p.id}/release`)], ['reverse', go(`/admin/payouts/${p.id}/reverse`)]]),
    el('div', {class: 'bar'}, payoutFrom > 0 ? button('prev', turn(-100)) : null, payoutFrom + items.length < total ? button('next', turn(100)) : null),
    ...section('bank_accounts', table(accounts.items, (a) => [['bank_view', look(a)]]))];
  }],
  moderation: [['reviews.moderate', 'disputes.review'], async () => {
    const parts = [];
    if (can('reviews.moderate')) {
      const flags = await get('/admin/moderation');
      const reviews = await get('/admin/reviews');
      const mark = (id, action) => async () => { await post('/admin/moderation/' + id, {action}); await route(); };
      const review = (id, action) => async () => { await post('/admin/reviews/' + id, {action}); await route(); };
      parts.push(...section('flags_queue', table(flags.items, (f) => [['dismiss', mark(f.id, 'dismiss')], ['strike', mark(f.id, 'strike')]])),
        ...section('reviews', table(reviews.items, (r) => [['publish', review(r.id, 'publish')], ['reject', review(r.id, 'reject')]])));
    }
    if (can('disputes.review')) {
      const d = await get('/admin/disputes');
      parts.push(...section('disputes', table(d.items, (x) => [
        ['transcript', async () => show('transcript', await get(`/admin/disputes/${x.id}/transcript`))],
        ['resolve', () => act('resolve', [['rupees', 'number', '0'], ['note']], (v) => post(`/admin/disputes/${x.id}/resolve`, {refund_paise: Math.round(Number(v.rupees) * 100), note: v.note}, true))],
      ])));
    }
    return parts;
  }],
  tickets: ['tickets.handle', async () => {
    const parts = [];
    for (const status of ['open', 'answered', 'closed']) {
      const {items} = await get('/admin/tickets?status=' + status);
      parts.push(...section(status, table(items, (x) => [
        ['view', async () => show('view', await get('/admin/tickets/' + x.id))],
        ['reply', () => act('reply', [['body', 'textarea']], (v) => post(`/admin/tickets/${x.id}/messages`, v))],
        [status === 'closed' ? 'reopen' : 'close_ticket', async () => { await post(`/admin/tickets/${x.id}/status`, {status: status === 'closed' ? 'open' : 'closed'}); await route(); }],
      ])));
    }
    return parts;
  }],
  grievances: ['grievances.handle', async () => {
    const {items, total} = await get('/admin/grievances?offset=' + grievanceFrom);
    const turn = (by) => async () => { grievanceFrom += by; await route(); };
    const move = (g, status) => () => act(status, [['note', 'textarea']], (v) => post('/admin/grievances/' + g.id, {status, note: v.note}));
    return [el('div', {class: 'bar'}, button('add', () => act('add', [['source', 'select', ['email', 'letter', 'phone', 'other']], ['summary', 'textarea']], (v) => post('/admin/grievances', v)))),
      table(items, (g) => g.status === 'resolved' ? [] : [g.status === 'received' && ['acknowledged', move(g, 'acknowledged')], ['resolved', move(g, 'resolved')]]),
      el('div', {class: 'bar'}, grievanceFrom > 0 ? button('prev', turn(-50)) : null, grievanceFrom + items.length < total ? button('next', turn(50)) : null)];
  }],
  breaches: ['privacy.records', async () => {
    const {items} = await get('/admin/breaches');
    const iso = (v) => v ? new Date(v).toISOString() : null;
    return [el('div', {class: 'bar'}, button('add', () => act('add', [['detected_at', 'datetime-local'], ['occurred_at', 'datetime-local'], ['summary', 'textarea'], ['data_types'], ['affected_count', 'number']],
      (v) => post('/admin/breaches', {detected_at: iso(v.detected_at), occurred_at: iso(v.occurred_at), summary: v.summary, data_types: v.data_types, affected_count: v.affected_count === '' ? null : Number(v.affected_count)})))),
      table(items, (b) => [['update', () => act('update', [['actions', 'textarea', b.actions], ['board_notified_at', 'datetime-local'], ['users_notified_at', 'datetime-local'], ['status', 'select', ['open', 'closed']]],
        (v) => post('/admin/breaches/' + b.id, {actions: v.actions, board_notified_at: iso(v.board_notified_at), users_notified_at: iso(v.users_notified_at), status: v.status}))]])];
  }],
  flags: ['flags.edit', async () => {
    const {items} = await get('/admin/flags');
    return [table(items, (f) => [[f.enabled ? 'switch_off' : 'switch_on', () => act(f.enabled ? 'switch_off' : 'switch_on', [['reason']], (v) => put('/admin/flags/' + f.name, {enabled: !f.enabled, reason: v.reason}))]])];
  }],
  updates: ['updates.manage', async () => {
    const [d, ch] = await Promise.all([get('/admin/updates/dashboard'), get('/admin/updates/channels')]);
    const pick = el('select', {'aria-label': t('f_status')}, ...['review_pending', 'approved', 'rejected', '']
      .map((v) => el('option', {value: v}, v ? t('s_' + v) : t('all'))));
    const list = el('div');
    const load = async () => {
      const {items} = await get('/admin/updates/templates' + (pick.value ? '?status=' + pick.value : ''));
      const full = new Map(items.map((x) => [x.template_id + ' ' + x.lang, x]));
      const rows = items.map(({body, hash, ...row}) => row);
      // the decision is made with the text on screen, and holds only for that text
      const decide = (row, status) => [status, async () => {
        const x = full.get(row.template_id + ' ' + row.lang);
        const yes = await ask(status, [], el('pre', {}, x.body));
        if (!yes) return;
        await post('/admin/updates/templates/review', {template_id: x.template_id, lang: x.lang, status: status === 'approve' ? 'approved' : 'rejected', hash: x.hash});
        await load();
        say(t('done'));
      }];
      list.replaceChildren(table(rows, (row) => [['view', async () => show('view', full.get(row.template_id + ' ' + row.lang).body)],
        row.status !== 'approved' && decide(row, 'approve'), row.status !== 'rejected' && decide(row, 'reject')]));
    };
    pick.addEventListener('change', () => guard(load));
    pick.value = 'review_pending';
    await load();
    const change = (c, key, label) => [label, () => act(label, [['reason']], (v) => put('/admin/updates/channels/' + c.channel, {[key]: !c[key], reason: v.reason}))];
    return [
      ...section('subscribers', table(d.subscribers), el('p', {}, t('f_free_months') + ': ' + d.free_months)),
      ...section('sends', table(d.sends)),
      ...section('channels', table(ch.items, (c) => [
        change(c, 'killed', c.killed ? 'switch_on' : 'switch_off'),
        c.channel === 'whatsapp' && change(c, 'marketing_paused', c.marketing_paused ? 'marketing_resume' : 'marketing_pause'),
        c.channel === 'whatsapp' && ['daily_limit', () => act('daily_limit', [['daily_limit', 'number', c.daily_limit], ['reason']],
          (v) => put('/admin/updates/channels/whatsapp', {daily_limit: v.daily_limit === '' ? null : Number(v.daily_limit), reason: v.reason}))],
      ])),
      ...section('whatsapp', table([d.whatsapp])),
      ...section('opt_outs', table([d.opt_outs])),
      ...section('questions', table([d.questions])),
      ...section('revenue', el('p', {}, t('revenue_note')), table(d.revenue)),
      ...section('templates', el('div', {class: 'bar'}, pick), list),
    ];
  }],
  ai_review: ['flags.edit', async () => {
    const d = await get('/admin/ai-review'), s = d.settings;
    const first = (list, value) => [value, ...list.filter((o) => o !== value)].map((o) => [o, S['adm_ai_' + o] || o]);
    const change = () => act('edit', [
      ['ai_mode', 'select', first(d.choices.mode, s.mode)], ['ai_model', 'select', first(d.choices.model, s.model)],
      ['ai_effort', 'select', first(d.choices.effort, s.effort)], ['ai_reports', 'text', s.reports.join(', ')],
      ['ai_monthly_cap', 'number', s.monthly_cap_inr], ['ai_report_cap', 'number', s.report_cap_inr],
      ['ai_wait', 'number', s.max_wait_minutes], ['ai_use_edits', 'select', s.use_edits ? ['yes', 'no'] : ['no', 'yes']]],
      (v) => put('/admin/ai-review/settings', {mode: v.ai_mode, model: v.ai_model, effort: v.ai_effort,
        reports: v.ai_reports.split(',').map((r) => r.trim()).filter(Boolean), monthly_cap_inr: Number(v.ai_monthly_cap),
        report_cap_inr: Number(v.ai_report_cap), max_wait_minutes: Number(v.ai_wait), use_edits: v.ai_use_edits === 'yes'}));
    const word = (v) => S['adm_ai_w_' + v] || v;
    const words = (list, ...keys) => list.map((o) => ({...o, ...Object.fromEntries(keys.map((k) => [k, word(o[k])]))}));
    const shown = $('ai_found') || el('div', {id: 'ai_found'});
    shown.replaceChildren();
    const open = async (r) => {
      const one = await get('/admin/ai-review/' + r.id);
      shown.replaceChildren(...section('ai_found', table(words(one.items, 'kind', 'severity', 'outcome'))), ...section('ai_scores', table(one.scores)));
      shown.scrollIntoView();
    };
    return [
      el('p', {}, t('ai_about')),
      el('p', {}, el('strong', {}, t(d.running ? 'ai_running' : 'ai_stopped')), d.key_set ? '' : ' ' + t('e_aiKeyNeeded')),
      table([{...s, mode: S['adm_ai_' + s.mode] || s.mode, reports: s.reports.join(', ')}]),
      el('div', {class: 'bar'}, button('edit', change)),
      ...section('ai_spent', table(d.spent)),
      ...section('ai_days', table(words(d.last_30_days, 'state'))),
      ...section('ai_recent', table(words(d.items, 'state', 'mode'), (r) => ['queued', 'sent'].includes(d.items.find((o) => o.id === r.id).state) ? [] : [['ai_open', () => open(r)]])),
      shown,
    ];
  }],
  settings: ['site.edit', async () => {
    const [s, b] = await Promise.all([get('/admin/settings'), get('/admin/billing')]);
    const rows = (o) => Object.entries(o).map(([key, value]) => ({key, value}));
    const numeric = ['grievance_ack_hours', 'grievance_resolve_days'];
    return [
      ...section('site', table(rows(s.site), (r) => [['edit', () => act('edit', [['value', 'text', r.value === null ? '' : r.value]],
        (v) => put('/admin/settings/site', {key: r.key, value: v.value === '' ? null : numeric.includes(r.key) ? Number(v.value) : v.value}))]])),
      ...section('consult', table(rows(s.consult), (r) => [['edit', () => act('edit', [['value', 'textarea', JSON.stringify(r.value)]],
        (v) => put('/admin/consult/settings', {key: r.key, value: JSON.parse(v.value)}))]])),
      ...section('billing', el('pre', {}, JSON.stringify(b, null, 2))),
      el('div', {class: 'bar'}, button('price', () => act('price', [['kind', 'select', ['report', 'plan']], ['id'], ['rupees', 'number']],
        (v) => put('/admin/billing/prices', {kind: v.kind, id: v.id, price_paise: Math.round(Number(v.rupees) * 100)})))),
    ];
  }],
  store: ['store.manage', async () => {
    const [items, paid, shipped, returns] = await Promise.all([get('/admin/store/items'),
      ...['paid', 'shipped', 'return_requested'].map((s) => get('/admin/store/orders?status=' + s))]);
    const words = (v) => [['name_mr', 'text', v.names?.mr || ''], ['name_hi', 'text', v.names?.hi || ''], ['name_en', 'text', v.names?.en || ''],
      ['about_mr', 'textarea', v.about?.mr || ''], ['about_hi', 'textarea', v.about?.hi || ''], ['about_en', 'textarea', v.about?.en || ''],
      ['rupees', 'number', v.price_paise ? v.price_paise / 100 : ''], ...(v.id ? [] : [['stock', 'number', 0]]), ['active', 'select', v.active ? ['yes', 'no'] : ['no', 'yes']]];
    const item = (kind, v) => ({kind, names: {mr: v.name_mr, hi: v.name_hi, en: v.name_en},
      about: {mr: v.about_mr, hi: v.about_hi, en: v.about_en}, price_paise: Math.round(Number(v.rupees) * 100),
      stock: Number(v.stock || 0), active: v.active === 'yes'});
    const move = (o, name, url) => [name, () => act(name, [['tracking', 'text', o.tracking]], (v) => post(url, {tracking: v.tracking}))];
    const orders = (list) => table(list.map(({lines, address, ...o}) => ({id: o.id, kind: o.kind, lines, address, return_reason: o.return_reason, status: o.status, price_paise: o.price_paise, tracking: o.tracking})), (o) => [
      o.kind === 'physical' && o.status === 'paid' && move(o, 'ship', `/admin/store/orders/${o.id}/ship`),
      o.status === 'shipped' && move(o, 'deliver', `/admin/store/orders/${o.id}/deliver`),
      o.kind === 'puja' && o.status === 'paid' && move(o, 'puja_done', `/admin/store/orders/${o.id}/done`),
      can('money.refund') && o.status === 'paid' && ['cancel_order', () => act('cancel_order', [['reason', 'textarea']], (v) => post(`/admin/store/refunds/${o.id}/cancel`, {reason: v.reason}, true))],
      o.status === 'return_requested' && move(o, 'return_reject', `/admin/store/orders/${o.id}/return_reject`),
      can('money.refund') && o.status === 'return_requested' && ['return_accept', () => act('return_accept', [['restock', 'select', ['yes', 'no']], ['reason', 'textarea']],
        (v) => post(`/admin/store/refunds/${o.id}/return_accept`, {restock: v.restock === 'yes', reason: v.reason}, true))],
    ]);
    return [
      el('div', {class: 'bar'}, ...['physical', 'puja'].map((kind) => button('add_' + kind, () => act('add_' + kind, words({}), (v) => post('/admin/store/items', item(kind, v)))))),
      table(items.items.map(({names, about, ...i}) => i), (i) => {
        const full = items.items.find((x) => x.id === i.id);
        return [['edit', () => act('edit', words(full), (v) => put('/admin/store/items/' + i.id, item(i.kind, v)))],
          i.kind === 'physical' && ['stock', () => act('stock', [['delta', 'number'], ['reason']],
            (v) => post(`/admin/store/items/${i.id}/stock`, {delta: Number(v.delta), reason: v.reason}, true))],
          i.kind === 'puja' && ['partner', async () => {
            const list = (await get('/admin/partners')).items.filter((x) => x.active);
            await act('partner', [['partner', 'select', [['', '—'], ...list.map((x) => [x.id, x.name])]]],
              (v) => put(`/admin/store/items/${i.id}/partner`, {partner_id: v.partner}));
          }],
          i.kind === 'puja' && ['slot', () => act('slot', [['starts_at', 'datetime-local'], ['capacity', 'number']],
            (v) => post(`/admin/store/items/${i.id}/slots`, {starts_at: new Date(v.starts_at).toISOString(), capacity: Number(v.capacity)}))]];
      }),
      ...section('orders', orders([...paid.items, ...shipped.items, ...returns.items])),
    ];
  }],
  partners: [['store.manage', 'money.payout'], async () => {
    const out = [];
    const fields = (p) => [['partner_kind', 'select', p.kind === 'pandit' ? ['pandit', 'temple'] : ['temple', 'pandit']],
      ['name', 'text', p.name || ''], ['contact', 'text', p.contact || ''], ['active', 'select', p.active === false ? ['no', 'yes'] : ['yes', 'no']]];
    const body = (v) => ({kind: v.partner_kind, name: v.name, contact: v.contact, active: v.active === 'yes'});
    const keeper = can('store.manage');
    const {items: partners} = await get('/admin/partners');
    if (keeper) out.push(el('div', {class: 'bar'}, button('add', () => act('add', fields({}), (v) => post('/admin/partners', body(v))))));
    out.push(table(partners, (p) => [
      keeper && ['edit', () => act('edit', fields(p), (v) => put('/admin/partners/' + p.id, body(v)))],
      can('money.config') && ['commission', () => act('commission', [['commission_bps', 'number']], (v) => put(`/admin/partners/${p.id}/commission`, {commission_bps: v.commission_bps === '' ? null : Number(v.commission_bps)}))],
      can('money.payout') && ['bank', () => act('bank', [['account_name'], ['account_number'], ['ifsc'], ['upi']], (v) => put(`/admin/partners/${p.id}/bank`, v))],
      can('money.payout') && p.has_bank && ['bank_view', async () => show('bank_view', await get(`/admin/partners/${p.id}/bank`))],
    ]));
    if (keeper) {
      const {items} = await get('/admin/partners/orders/unassigned');
      const names = partners.filter((p) => p.active).map((p) => [p.id, p.name]);
      out.push(...section('unassigned', table(items, (o) => [
        ['partner', () => act('partner', [['partner', 'select', names], ['reason']],
          (v) => post(`/admin/partners/orders/${o.id}/assign`, {partner_id: v.partner, reason: v.reason}, true))],
      ])));
    }
    if (can('money.payout')) {
      const {items} = await get('/admin/partners/payouts/list');
      const go = async (url) => { await post(url, undefined, true); await route(); say(t('done')); };
      out.push(...section('payouts', el('div', {class: 'bar'}, button('payout_run', () => go('/admin/partners/payouts/run'))),
        table(items, (p) => [
          p.status === 'pending' && !p.changed && ['release', () => act('release', [['reference'], ['reason']], (v) => post(`/admin/partners/payouts/${p.id}/release`, v, true))],
          p.status !== 'reversed' && ['reverse', () => act('reverse', p.status === 'paid' ? [['return_reference'], ['reason']] : [['reason']],
            (v) => post(`/admin/partners/payouts/${p.id}/reverse`, v, true))],
        ])));
    }
    return out;
  }],
  live: ['store.manage', async () => {
    const {items} = await get('/admin/live');
    const fields = [['title_mr'], ['title_hi'], ['title_en'], ['about_mr', 'textarea'], ['about_hi', 'textarea'], ['about_en', 'textarea'],
      ['host'], ['starts_at', 'datetime-local'], ['minutes', 'number', 60], ['capacity', 'number', 50], ['rupees', 'number', 0]];
    return [el('div', {class: 'bar'}, button('add', () => act('add', fields, (v) => post('/admin/live', {
      titles: {mr: v.title_mr, hi: v.title_hi, en: v.title_en}, about: {mr: v.about_mr, hi: v.about_hi, en: v.about_en},
      host_astrologer_id: v.host, starts_at: new Date(v.starts_at).toISOString(), duration_minutes: Number(v.minutes),
      capacity: Number(v.capacity), price_paise: Math.round(Number(v.rupees) * 100)})))),
    table(items, (s) => [
      s.state === 'scheduled' && ['start', async () => { await post(`/admin/live/${s.id}/start`); await route(); }],
      s.state === 'live' && ['end', async () => { await post(`/admin/live/${s.id}/end`); await route(); }],
      ['scheduled', 'live', 'cancelled'].includes(s.state) && ['cancel_live', () => act('cancel_live', [], () => post(`/admin/live/${s.id}/cancel`))],
    ])];
  }],
  content: ['content.edit', async () => {
    const {items} = await get('/admin/content');
    const lang = el('select', {'aria-label': t('f_lang')}, ...['mr', 'hi', 'en'].map((v) => el('option', {value: v}, v)));
    const key = el('select', {'aria-label': t('p_content')}, ...items.map((i) => el('option', {value: i.key}, i.key + (i.drafts ? ' (' + i.drafts + ')' : ''))));
    const out = el('div');
    const open = async () => {
      const url = `/admin/content/${encodeURIComponent(key.value)}/${lang.value}`;
      const page = await get(url);
      const learn = page.key.startsWith('learn:');
      const words = (body) => learn ? body.body : JSON.stringify(body, null, 2);
      const box = el('textarea', {rows: 18, 'aria-label': t('f_body')});
      box.value = words(page.draft ? page.draft.body : page.live);
      const done = async (send) => { await send(); await open(); say(t('done')); };
      out.replaceChildren(el('p', {}, t(page.draft ? 'draft_saved' : 'live_text')), box, el('div', {class: 'bar'},
        button('save_draft', () => done(() => put(url, {body: learn ? {body: box.value} : JSON.parse(box.value), revision: page.draft ? page.draft.revision : 0}))),
        // what is published is the saved draft that was opened, never unsaved text
        page.draft ? button('publish', () => act('publish', [], () => post(url + '/publish', {revision: page.draft.revision}))) : null,
        page.history.length && page.history[0].status === 'published' ? button('withdraw', () => act('withdraw', [], () => post(url + '/withdraw'))) : null),
        ...section('history', table(page.history.map((v) => ({version: v.version, status: v.status, published_at: v.published_at, by: v.published_by, body: v.body})), (v) => [
          ['view', async () => show('view', words(v.body))],
        ])));
    };
    return [el('div', {class: 'bar'}, key, lang, button('view', open)), out];
  }],
  banners: ['content.edit', async () => {
    const {items, links} = await get('/admin/banners');
    const local = (v) => v ? new Date(new Date(v) - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 16) : '';
    const fields = (b) => [['lang', 'select', [b.lang || 'mr', 'mr', 'hi', 'en'].filter((v, i, a) => a.indexOf(v) === i)], ['title', 'text', b.title || ''],
      ['body', 'textarea', b.body || ''], ['link', 'select', [b.link || '', '', ...links].filter((v, i, a) => a.indexOf(v) === i)],
      ['starts_at', 'datetime-local', local(b.starts_at)], ['ends_at', 'datetime-local', local(b.ends_at)], ['active', 'select', b.active === false ? ['no', 'yes'] : ['yes', 'no']]];
    const data = (v) => ({...v, starts_at: new Date(v.starts_at).toISOString(), ends_at: new Date(v.ends_at).toISOString(), active: v.active === 'yes'});
    return [el('div', {class: 'bar'}, button('add', () => act('add', fields({}), (v) => post('/admin/banners', data(v))))),
      table(items, (b) => [['edit', () => act('edit', fields(b), (v) => put('/admin/banners/' + b.id, data(v)))]])];
  }],
  coupons: ['money.config', async () => {
    const {items} = await get('/admin/coupons');
    const when = (v) => v ? new Date(v).toISOString() : null;
    const num = (v) => v === '' ? null : Number(v);
    const local = (v) => v ? new Date(new Date(v) - new Date().getTimezoneOffset() * 60000).toISOString().slice(0, 16) : '';
    const rules = (c) => [['starts_at', 'datetime-local', local(c.starts_at)], ['ends_at', 'datetime-local', local(c.ends_at)],
      ['total_uses', 'number', c.total_uses ?? ''], ['uses_per_user', 'number', c.uses_per_user ?? 1], ['active', 'select', c.active === false ? ['no', 'yes'] : ['yes', 'no']]];
    const data = (v) => ({starts_at: when(v.starts_at), ends_at: when(v.ends_at), total_uses: num(v.total_uses), uses_per_user: num(v.uses_per_user), active: v.active === 'yes'});
    const add = () => act('add', [['code'], ['percent', 'number', ''], ['rupees', 'number', ''], ['products', 'select', ['report', 'subscription', 'both']], ['gateway_offer_id'], ...rules({})],
      (v) => post('/admin/coupons', {...data(v), code: v.code, percent_off: Number(v.percent), paise_off: Math.round(Number(v.rupees) * 100),
        products: v.products === 'both' ? ['report', 'subscription'] : [v.products], gateway_offer_id: v.gateway_offer_id}));
    return [el('div', {class: 'bar'}, button('add', add)),
      table(items, (c) => [['edit', () => act('edit', rules(c), (v) => put('/admin/coupons/' + c.code, data(v)))]])];
  }],
  audit: ['audit.view', async () => {
    const out = el('div');
    const actor = el('input', {placeholder: t('f_actor'), 'aria-label': t('f_actor')});
    const action = el('input', {placeholder: t('f_action'), 'aria-label': t('f_action')});
    const find = async () => {
      out.replaceChildren(await pages(`/admin/audit?actor=${encodeURIComponent(actor.value)}&action=${encodeURIComponent(action.value)}`));
    };
    await find();
    return [el('div', {class: 'bar'}, actor, action, button('search', find)), out];
  }],
  service_partners: [['astrologers.manage', 'money.payout'], async () => {
    const role = el('select', {'aria-label': t('f_role')}, ...['', 'astrologer', 'purohit'].map((v) => el('option', {value: v}, v ? t(v) : t('all'))));
    const state = el('select', {'aria-label': t('f_status')}, ...['', 'applied', 'test', 'checks', 'interview', 'approved', 'rejected', 'suspended'].map((v) => el('option', {value: v}, v ? t('s_' + v) : t('all'))));
    const out = el('div');
    const base = '/admin/service-partners';
    const manage = can('astrologers.manage');
    const open = async (id) => {
      const d = await get(`${base}/${id}`);
      const again = async () => { await open(id); say(t('done')); };
      const roles = Object.keys(d.roles || {});
      const refs = d.references || [], temples = d.temples || [];
      const run = async (title, fields, send) => { const v = await ask(title, fields); if (v) { await send(v); await again(); } };
      const bar = el('div', {class: 'bar'},
        manage && roles.length ? button('decision', () => run('decision', [['role', 'select', roles.map((r) => [r, t(r)])], ['action', 'select', ['approve', 'reject', 'suspend', 'reinstate']], ['reason']],
          (v) => post(`${base}/${id}/roles/${v.role}/decision`, {action: v.action, reason: v.reason}))) : null,
        manage && refs.length ? button('reference_check', () => run('reference_check', [['reference_id', 'select', refs.map((r) => [r.id, r.name])], ['outcome', 'select', ['positive', 'negative']], ['notes', 'textarea']],
          (v) => post(`${base}/references/${v.reference_id}`, {outcome: v.outcome, notes: v.notes}))) : null,
        manage && temples.length ? button('temple_check', () => run('temple_check', [['temple_id', 'select', temples.map((x) => [x.id, x.temple_name])], ['action', 'select', ['verify', 'reject']]],
          (v) => post(`${base}/temple-authorisations/${v.temple_id}`, {action: v.action}))) : null,
        manage && temples.length ? button('temple_file', () => run('temple_file', [['temple_id', 'select', temples.map((x) => [x.id, x.temple_name])]],
          async (v) => {
            const file = await get(`${base}/temple-authorisations/${v.temple_id}/file`);
            const kind = {'application/pdf': 'pdf', 'image/png': 'png', 'image/jpeg': 'jpg', 'image/webp': 'webp'}[file.type];
            el('a', {href: URL.createObjectURL(file), download: 'authorisation.' + kind}).click();
          })) : null,
        can('money.payout') ? button('bank_view', async () => {
          const {version, ...details} = await get(`${base}/${id}/bank`);
          show('bank_view', details);
          // what is verified is what was looked at
          if (details.kyc_status !== 'verified') $('dialog').append(button('verify', async () => { $('dialog').close(); await post(`${base}/${id}/kyc`, {version}); await again(); }));
        }) : null,
        can('money.config') && roles.length ? button('commission', () => run('commission', [['role', 'select', roles.map((r) => [r, t(r)])], ['commission_bps', 'number']],
          (v) => put(`${base}/${id}/roles/${v.role}/commission`, {commission_bps: v.commission_bps === '' ? null : Number(v.commission_bps)}))) : null);
      out.replaceChildren(el('h3', {}, d.display_name || id), bar, el('pre', {}, JSON.stringify(d, null, 2)));
    };
    const list = async () => {
      const query = [role.value && 'role=' + role.value, state.value && 'status=' + state.value].filter(Boolean).join('&');
      const table_ = await pages(base + (query ? '?' + query : ''), manage ? (x) => [['view', () => open(x.id)]] : null);
      out.replaceChildren(table_);
    };
    for (const f of [role, state]) f.addEventListener('change', () => guard(list));
    const parts = [el('div', {class: 'bar'}, role, state), out];
    if (manage) {
      await list();
      const r = await get(base + '/report');
      parts.push(...section('per_district', table(r.partners_per_district)), ...section('unserved', table(r.unserved)), ...section('conversion', table(r.conversion)));
    } else {
      const id = el('input', {placeholder: t('f_id'), 'aria-label': t('f_id')});
      parts.unshift(el('div', {class: 'bar'}, id, button('view', () => open(id.value.trim()))));
    }
    return parts;
  }],
  rites: ['astrologers.manage', async () => {
    const {items} = await get('/admin/rites');
    return [el('p', {}, t('rites_note')), table(items.map((r) => ({key: r.key, name: r.name || (r.names && r.names.en) || r.key, min_paise: r.min_paise, max_paise: r.max_paise, active: r.active, overridden: r.overridden})), (r) => [
      ['edit', () => act('edit', [['min_rupees', 'number', r.min_paise / 100], ['max_rupees', 'number', r.max_paise / 100], ['active', 'select', r.active ? ['yes', 'no'] : ['no', 'yes']]],
        (v) => put('/admin/rites/' + r.key, {min_paise: Math.round(Number(v.min_rupees) * 100), max_paise: Math.round(Number(v.max_rupees) * 100), active: v.active === 'yes'}))],
    ])];
  }],
  bookings: ['store.manage', async () => {
    const statuses = ['', 'awaiting_payment', 'offered', 'accepted', 'done', 'completed', 'cancelled', 'refunded', 'disputed'];
    const filter = el('select', {'aria-label': t('f_status')}, ...statuses.map((v) => el('option', {value: v}, v ? t('s_' + v) : t('all'))));
    const out = el('div');
    const list = async () => {
      const d = await get('/admin/bookings' + (filter.value ? '?status=' + filter.value : ''));
      const rows = d.items.map((b) => ({id: b.id, kind: b.kind, rite_key: b.rite_key, status: b.status, start_at: b.start_at, partner_name: b.partner_name,
        total_paise: b.price && b.price.total_paise, refunded_paise: b.refunded_paise, proof_overdue: b.proof_overdue,
        offers: (b.offers || []).map((o) => o.outcome || 'open').join(', ')}));
      out.replaceChildren(el('p', {}, Object.entries(d.counts || {}).map(([k, v]) => `${t('s_' + k)}: ${v}`).join(' · ')),
        table(rows, (b) => [
          ['view', async () => show('view', d.items.find((x) => x.id === b.id))],
          can('money.refund') && ['refund', async () => {
            const v = await ask('refund', [['rupees', 'number'], ['reason']]);
            if (!v) return;
            await post(`/admin/bookings/${b.id}/refund`, {reason: v.reason, ...(v.rupees === '' ? {} : {amount_paise: Math.round(Number(v.rupees) * 100)})}, true);
            await list(); say(t('done'));
          }],
          ['done', 'disputed'].includes(b.status) && ['complete', async () => {
            const v = await reason('complete');
            if (!v) return;
            await post(`/admin/bookings/${b.id}/complete`, v);
            await list(); say(t('done'));
          }],
        ]));
    };
    filter.addEventListener('change', () => guard(list));
    await list();
    return [el('div', {class: 'bar'}, filter), out];
  }],
  review_lists: ['reviews.moderate', async () => {
    const out = el('div');
    const pick = el('select', {'aria-label': t('p_review_lists')}, ...['wellbeing', 'safety', 'names', 'rites'].map((v) => el('option', {value: v}, t('list_' + v))));
    const open = async () => {
      const d = await get('/admin/review-lists/' + pick.value);
      out.replaceChildren(el('p', {}, `${t('f_file')}: ${d.file} · ${t('f_reviewed_by')}: ${d.reviewed_by || t('not_reviewed')}`), table(d.items));
    };
    pick.addEventListener('change', () => guard(open));
    await open();
    return [el('div', {class: 'bar'}, pick), out];
  }],
};
const allowed = (name) => [].concat(PAGES[name][0]).some(can);

function signOut() {
  kept('token', null); kept('second', null); me = null; step = 'email';
  signIn();
}

function signIn() {
  $('out').hidden = true;
  $('nav').replaceChildren();
  const input = el('input', {type: step === 'email' ? 'email' : 'text', inputmode: step === 'email' ? 'email' : 'numeric',
    autocomplete: step === 'email' ? 'email' : 'one-time-code', 'aria-label': t(step), required: ''});
  const send = async () => {
    const value = input.value.trim();
    if (step === 'email') { address = value; await post('/auth/otp/request', {email: value}); step = 'code'; return signIn(); }
    if (step === 'code') { kept('token', (await post('/auth/otp/verify', {email: address, code: value})).token); return start(); }
    kept('second', (await post('/admin/auth/totp', {code: value})).session);
    return start();
  };
  const form = el('form', {onsubmit: (e) => { e.preventDefault(); guard(send); }},
    el('h2', {}, t(step)), el('p', {}, t(step + '_help')), el('div', {class: 'bar'}, input, el('button', {}, t('ok'))));
  $('main').replaceChildren(form);
  input.focus();
}

async function start() {
  if (!kept('token')) return signIn();
  try { me = await get('/admin/me'); } catch (e) { kept('token', null); step = 'email'; signIn(); throw e; }
  $('out').hidden = false;
  if (me.second_step.required && !kept('second')) {
    step = 'totp';
    signIn();
    if (!me.second_step.enrolled) {
      const s = await post('/admin/auth/totp/enroll');
      $('main').append(el('div', {class: 'card'}, t('enroll_help'), el('pre', {}, s.secret), el('a', {href: s.uri}, t('enroll_open'))));
    }
    return;
  }
  await route();
}

async function route() {
  if (!me) return;
  const names = Object.keys(PAGES).filter(allowed);
  let name = location.hash.slice(1);
  if (!names.includes(name)) name = names[0];
  $('nav').replaceChildren(...names.map((n) => el('a', {href: '#' + n, 'aria-current': n === name ? 'page' : false}, t('p_' + n))));
  say('');
  if (name) $('main').replaceChildren(...await PAGES[name][1]());
}

async function language(lang) {
  S = await (await fetch('/admin/strings?lang=' + lang)).json();
  document.documentElement.lang = lang;
  document.title = t('title');
  $('title').textContent = t('title');
  $('out').textContent = t('sign_out');
}

window.addEventListener('hashchange', () => guard(route));
$('lang').addEventListener('change', (e) => guard(async () => {
  localStorage.setItem('admin_lang', e.target.value);
  await language(e.target.value);
  if (me && (!me.second_step.required || kept('second'))) await route(); else signIn();
}));
$('out').addEventListener('click', () => guard(async () => { try { await post('/auth/logout'); } finally { signOut(); } }));
guard(async () => {
  $('lang').value = localStorage.getItem('admin_lang') || 'en';
  await language($('lang').value);
  await start();
});
