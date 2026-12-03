// Site safety: a teaching version of the safety layer around a learning app that runs AI tasks on the learner's own
// AI account. Six small parts, each usable on its own:
//
//   politeCheck      texts other people read (feedback, display names): offensive words are blocked, not hidden
//   Warnings         each block is a warning kept only in that learner's own account data; at a set number the
//                    account is locked until the owner reviews it (nothing is deleted by itself)
//   CostCap          a monthly cost cap for the learner's own AI key, counted on the learner's device
//   botGuard         self-named AI crawlers get a plain no; the connector paths are left to the sign-in
//   PersonCheck      a robot check now and then for signed-in users, only when a main page opens
//   sealText         owner data (reports) locked with AES-GCM before it goes to storage
//
// The words, names, limits and messages below are invented for this example. They are not the ones any live app uses.
// Learners only ever see calm, plain messages; the messages never explain how a check works.

export const CONFIG = {
  lockAt: 3,             // warnings before the account is locked
  keepWarnings: 20,      // records kept per account
  capDefault: 20,        // monthly own-key cap, in euros
  capMax: 200,
  checkDays: 5,          // person check span (the owner can change it; 0 = off)
  hardAfterHours: { span: 24, unusual: 1 }, // a check skipped this long stops the API for that account
};

export const MESSAGES = {
  offensive: 'Your message has words that are not allowed here, so it was not sent. Please write it again politely.',
  note: n => `This is warning ${n} of ${CONFIG.lockAt}. Please keep messages polite. At ${CONFIG.lockAt} warnings the account is locked.`,
  locked: `This account is locked because of ${CONFIG.lockAt} warnings. If you think this is a mistake, write to us and we will look at it.`,
  cap: 'Your monthly cap for your own AI key is reached. You can change the cap on the My AI page.',
  capWarning: 'This cap is only our attempt to limit the cost. Before you use your key here, set a spending limit for it with your AI company. We are not responsible for charges if you do not.',
  person: 'Please confirm that you are a person first. Open a main page to see the short check.',
  failed: 'The check did not pass, so this device was signed out to keep your account safe. Log in again to go on.',
  bot: 'Automated access to this site is not allowed.',
};

export class SafetyError extends Error {
  constructor(status, message, extra = {}) { super(message); this.status = status; Object.assign(this, extra); }
}

// ---------- politeCheck: invented placeholder words stand in for a real list
const ROOTS = ['grumbo', 'snarkle', 'blorf'];
const LEET = { 0: 'o', 1: 'i', 3: 'e', 4: 'a', 5: 's', 7: 't', '@': 'a', $: 's' };
const fold = s => String(s ?? '').toLowerCase().replace(/[013457@$]/g, ch => LEET[ch]).replace(/[^a-z\s]/g, '').replace(/(.)\1{2,}/g, '$1');
export const isOffensive = text => { const words = fold(text).split(/\s+/); return words.some(w => ROOTS.some(r => w.startsWith(r))); };
/** Throws a 422 with a warning tag when any text has an offensive word. */
export function politeCheck(...texts) {
  const bad = texts.find(t => isOffensive(t));
  if (bad !== undefined) throw new SafetyError(422, MESSAGES.offensive, { warn: 'offensive', blocked: String(bad) });
}

// ---------- Warnings: the record lives in the learner's own account object
export const Warnings = {
  count: acct => (acct.warnings || []).filter(w => !w.cleared).length,
  /** Adds a warning; locks at CONFIG.lockAt. The owner never gets a warning. Returns { count, locked, ownerNote }. */
  add(acct, type, text, now = new Date()) {
    if (acct.role === 'owner') return { count: 0, locked: false, ownerNote: null };
    acct.warnings = (acct.warnings || []).concat({ at: now.toISOString(), type, text: String(text).replace(/\s+/g, ' ').trim().slice(0, 300) }).slice(-CONFIG.keepWarnings);
    const count = Warnings.count(acct);
    let locked = false;
    if (count >= CONFIG.lockAt && !acct.locked) { acct.locked = { at: now.toISOString() }; locked = true; }
    // the owner's note says who, not what: the blocked text stays in the learner's own data
    return { count, locked, ownerNote: locked ? { account: acct.id, message: `Account locked after ${CONFIG.lockAt} warnings. Review it.` } : null };
  },
  /** The answer the learner sees: the plain message plus the warning line; never the blocked text. */
  answer(err, result) {
    return { status: result.locked ? 403 : err.status, error: result.locked ? MESSAGES.locked : `${err.message} ${MESSAGES.note(result.count)}`, warning: { count: result.count, of: CONFIG.lockAt, locked: result.locked } };
  },
  clear(acct) { acct.warnings = (acct.warnings || []).map(w => ({ ...w, cleared: true })); },
  unlock(acct) { delete acct.locked; Warnings.clear(acct); },
  isLocked: acct => !!(acct && acct.role !== 'owner' && acct.locked),
};

// ---------- CostCap: counted where the key is used (the learner's device), never on the server
export class CostCap {
  constructor(store = new Map()) { this.store = store; }
  key(now = new Date()) { return 'month:' + now.toISOString().slice(0, 7); }
  cap() { const n = Number(this.store.get('cap')); return Number.isFinite(n) && n >= 1 && n <= CONFIG.capMax ? n : CONFIG.capDefault; }
  setCap(n) { n = Number(n); if (!Number.isFinite(n) || n < 1 || n > CONFIG.capMax) throw new SafetyError(400, `Choose a cap from 1 to ${CONFIG.capMax} euros.`); this.store.set('cap', n); return n; }
  spent(now) { return Number(this.store.get(this.key(now)) || 0); }
  /** Before a task: refuses when this month's cost has reached the cap. */
  before(now) { if (this.spent(now) >= this.cap()) throw new SafetyError(402, MESSAGES.cap, { code: 'own_cap' }); }
  /** After a task: adds its cost (list price; one dollar is counted as one euro, which errs on the safe side). */
  add(cost, now) { this.store.set(this.key(now), this.spent(now) + Math.max(0, Number(cost) || 0)); }
}

// ---------- botGuard: invented crawler names
export const AI_BOTS = /\b(ExampleAIBot|SampleTrainCrawler|DemoScrapeAgent)\b/i;
const CONNECTOR = /^\/(mcp|oauth|\.well-known)(\/|$)/;
/** { status, body } to send back, or null to go on. */
export function botGuard({ path, userAgent }) {
  if (CONNECTOR.test(path)) return null;
  return AI_BOTS.test(userAgent || '') ? { status: 403, body: MESSAGES.bot } : null;
}
export const robotsTxt = (bots = ['ExampleAIBot', 'SampleTrainCrawler', 'DemoScrapeAgent']) =>
  bots.map(b => `User-agent: ${b}`).join('\n') + '\nDisallow: /\n\nUser-agent: *\nAllow: /\nDisallow: /api/\n';

// ---------- PersonCheck
const DAY = 86400000, HOUR = 3600000;
const spread = s => { let h = 7; for (const ch of String(s)) h = (h * 31 + ch.charCodeAt(0)) >>> 0; return 0.75 + (h % 51) / 100; };
/** Main pages only (one level deep), never inside a quiz, a test or the exam. */
export const calmPage = path => /^\/[a-z-]*$/.test(path) && !/^\/(exam|login|signup)$/.test(path);
export const PersonCheck = {
  /** { due, hard } for an account: due = show at the next calm page; hard = the API waits for the check. */
  state(acct, days = CONFIG.checkDays, now = Date.now()) {
    if (!acct || acct.role === 'owner' || !days) return { due: false, hard: false };
    const asked = Date.parse(acct.checkAsked || '') || 0;
    if (acct.unusual) return { due: true, hard: !!asked && now - asked > CONFIG.hardAfterHours.unusual * HOUR };
    const base = Date.parse(acct.checkedAt || '') || Date.parse(acct.createdAt || '') || now;
    const due = now >= base + days * spread(acct.id + '|' + (acct.checkedAt || '')) * DAY;
    return { due, hard: due && !!asked && now - asked > CONFIG.hardAfterHours.span * HOUR };
  },
  passed(acct, now = new Date()) { acct.checkedAt = now.toISOString(); delete acct.unusual; delete acct.checkAsked; },
  /** A failed check ends this device's session (the caller removes it). */
  failed: () => ({ status: 403, error: MESSAGES.failed, signedOut: true }),
};

// ---------- sealText: AES-GCM with a key made from the owner's secret
const enc = new TextEncoder(), dec = new TextDecoder();
async function keyFrom(secret) {
  if (String(secret || '').length < 16) return null;
  const raw = await crypto.subtle.digest('SHA-256', enc.encode('reports|' + secret));
  return crypto.subtle.importKey('raw', raw, { name: 'AES-GCM' }, false, ['encrypt', 'decrypt']);
}
const TAG = 'SEAL1.';
export async function sealText(secret, text) {
  const key = await keyFrom(secret);
  if (!key) return String(text);
  const iv = crypto.getRandomValues(new Uint8Array(12));
  const ct = new Uint8Array(await crypto.subtle.encrypt({ name: 'AES-GCM', iv }, key, enc.encode(String(text))));
  return TAG + Buffer.from([...iv, ...ct]).toString('base64');
}
export async function openText(secret, text) {
  const s = String(text);
  if (!s.startsWith(TAG)) return s;
  const key = await keyFrom(secret);
  if (!key) throw new SafetyError(409, 'This copy is locked and no secret is set.');
  try {
    const all = Buffer.from(s.slice(TAG.length), 'base64');
    return dec.decode(await crypto.subtle.decrypt({ name: 'AES-GCM', iv: all.subarray(0, 12) }, key, all.subarray(12)));
  } catch { throw new SafetyError(409, 'This copy cannot be opened with this secret.'); }
}
