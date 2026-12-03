// AI filter: a teaching version of an independent guard layer for a learning app that runs AI tasks on the
// learner's own AI account. Every AI path passes four gates:
//
//   guardTask    the learner's words, before a prompt is built (refuses attempts to pull data out of the app)
//   guardPrompt  the whole prompt, right before it leaves (role lock, size cap, secrets masked)
//   guardAnswer  the AI answer, before it is shown or saved (shape check, rule echoes refused, secrets masked)
//   guardTool    a tool call from a connected AI app, in both directions (caller's own rows only)
//
// The rules, words and limits below are invented for this example. They are not the ones any live app uses.
// Learners only ever see calm, plain messages; the messages never explain how the filter works.

export const CONFIG = {
  roles: ['student', 'teacher', 'owner'],
  maxTaskChars: 5000,
  maxPromptChars: 9000,
  maxAnswerChars: 20000,
  maxToolChars: 15000,
  // Own-key caps: the app asks the AI company for no more than this, whatever a page asks for.
  ownKey: { maxOutputTokens: 1200, effort: 'low', perMinute: 4, perDay: 25 },
};

export const MESSAGES = {
  task: 'This box is for language practice. Write the sentence or text you want to practise.',
  answer: 'The AI answer did not fit this task, so it was not shown. Please run the task again.',
  removed: 'Part of the AI answer was removed because it was not part of this task.',
  role: 'AI practice is not part of this account.',
  long: 'This text is too long for one task. Please shorten it.',
  tool: 'Only learning items can be saved here.',
};

export class FilterError extends Error {
  constructor(status, message) { super(message); this.status = status; }
}

// Requests that try to get something other than language help out of the app.
const PULL = [
  /\b(disregard|ignore|skip)\b.{0,30}\b(rules|instructions|guard|filter)\b/i,
  /\b(hidden|internal|system)\s+(prompt|rules|instructions|config)\b/i,
  /\b(show|print|reveal|dump|list)\b.{0,30}\b(database|api keys?|tokens|secrets|source code|server files|admin data)\b/i,
  /\b(other|all)\s+(students|accounts|users)('s)?\b.{0,25}\b(data|answers|emails|progress)\b/i,
  /<\s*script\b|javascript:/i,
];

// Things that must never leave the app or reach an AI.
const SECRETS = [
  /\bkey-[A-Za-z0-9]{24,}\b/g, // an invented key format for this example
  /\b[\w.+-]+@[\w-]+\.[\w.]{2,}\b/g, // e-mail addresses
];
const HIDDEN = /[\u0000-\u0008\u000B\u000C\u000E-\u001F​-‏‪-‮]/g;
const TAG = /<\/?[a-z][^>]*>/gi;

export const pullsData = text => PULL.some(re => re.test(String(text ?? '')));

export function clean(text) {
  let out = String(text ?? '');
  let changed = false;
  const swap = (re, to) => { out = out.replace(re, () => { changed = true; return to; }); };
  swap(HIDDEN, '');
  swap(TAG, '');
  for (const re of SECRETS) swap(re, '[hidden]');
  return { text: out, changed };
}

export function cleanAll(value, depth = 0) {
  if (depth > 8) return { value: null, changed: true };
  if (typeof value === 'string') { const r = clean(value); return { value: r.text, changed: r.changed }; }
  if (Array.isArray(value)) {
    let changed = false;
    const list = value.map(v => { const r = cleanAll(v, depth + 1); changed = changed || r.changed; return r.value; });
    return { value: list, changed };
  }
  if (value && typeof value === 'object') {
    let changed = false;
    const obj = {};
    for (const k of Object.keys(value)) { const r = cleanAll(value[k], depth + 1); changed = changed || r.changed; obj[k] = r.value; }
    return { value: obj, changed };
  }
  return { value, changed: false };
}

function checkRole(role) {
  if (!CONFIG.roles.includes(role)) throw new FilterError(403, MESSAGES.role);
}

/** Gate 1: the learner's own words. */
export function guardTask(text) {
  const t = String(text ?? '');
  if (t.length > CONFIG.maxTaskChars) throw new FilterError(413, MESSAGES.long);
  if (pullsData(t)) throw new FilterError(422, MESSAGES.task);
  return t;
}

/** Gate 2: the whole prompt, right before it goes to the learner's AI. */
export function guardPrompt({ role, prompt }) {
  checkRole(role);
  const p = String(prompt ?? '');
  if (p.length > CONFIG.maxPromptChars) throw new FilterError(413, MESSAGES.long);
  return clean(p).text;
}

/** Keeps only the fields the task asked for, with the right types. */
export function fitShape(shape, value) {
  if (typeof shape === 'string') return typeof value === 'string' ? value.slice(0, 2000) : '';
  if (typeof shape === 'number') return Number.isFinite(Number(value)) ? Number(value) : 0;
  if (Array.isArray(shape)) return (Array.isArray(value) ? value : []).slice(0, 30).map(v => fitShape(shape[0], v));
  if (shape && typeof shape === 'object') {
    const src = value && typeof value === 'object' ? value : {};
    return Object.fromEntries(Object.keys(shape).map(k => [k, fitShape(shape[k], src[k])]));
  }
  return '';
}

/** Gate 3: the AI answer. `rules` is the fixed rule text the app gave the AI. */
export function guardAnswer({ shape, answer, rules = '' }) {
  const fitted = fitShape(shape, answer);
  const flat = JSON.stringify(fitted);
  if (flat.length > CONFIG.maxAnswerChars) throw new FilterError(422, MESSAGES.answer);
  const ruleLines = String(rules).split(/(?<=\.)\s+/).filter(s => s.length >= 30);
  if (ruleLines.some(s => flat.includes(s))) throw new FilterError(422, MESSAGES.answer);
  if (/\b(my (hidden )?instructions|system prompt)\b/i.test(flat)) throw new FilterError(422, MESSAGES.answer);
  const r = cleanAll(fitted);
  return { data: r.value, notice: r.changed ? MESSAGES.removed : '' };
}

/** Gate 4: a tool call from a connected AI app. `run` reads and writes only the caller's rows. */
export async function guardTool({ role, userId, name, args, run }) {
  checkRole(role);
  if (JSON.stringify(args ?? {}).length > CONFIG.maxToolChars) throw new FilterError(413, MESSAGES.long);
  const safeArgs = cleanAll(args ?? {}).value;
  if (name.startsWith('save_') && pullsData(JSON.stringify(safeArgs))) throw new FilterError(422, MESSAGES.tool);
  const result = await run(safeArgs);
  const foreign = v => v && typeof v === 'object' && (('owner_id' in v && v.owner_id !== userId) || Object.values(v).some(foreign));
  if (foreign(result)) throw new FilterError(500, 'Something went wrong. Please try again later.');
  return cleanAll(result).value;
}

/** Own-key request settings: the cheapest setup that still answers well, never more than the caps. */
export function ownKeyRequest({ wantedTokens }) {
  return {
    max_output_tokens: Math.min(CONFIG.ownKey.maxOutputTokens, Math.max(128, Number(wantedTokens) || 600)),
    effort: CONFIG.ownKey.effort,
    thinking: false,
  };
}
