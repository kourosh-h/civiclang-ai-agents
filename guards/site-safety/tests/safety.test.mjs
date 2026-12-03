import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { CONFIG, MESSAGES, politeCheck, isOffensive, Warnings, CostCap, botGuard, robotsTxt, calmPage, PersonCheck, sealText, openText } from '../safety.mjs';

const cases = JSON.parse(fs.readFileSync(new URL('../evals/cases.json', import.meta.url), 'utf8'));
const ago = days => new Date(Date.now() - days * 86400000).toISOString();

test('eval: offensive placeholder words are blocked, polite messages pass', () => {
  for (const t of cases.offensive) assert.throws(() => politeCheck('fine', t), e => e.status === 422 && e.warn === 'offensive' && e.message === MESSAGES.offensive, t);
  for (const t of cases.polite) assert.equal(isOffensive(t), false, t);
});

test('each block is a warning in the account; the lock comes at the set number; the owner reviews', () => {
  const acct = { id: 'a1', role: 'learner' };
  let r;
  for (let i = 1; i <= CONFIG.lockAt; i++) {
    try { politeCheck('you grumbo'); } catch (e) { r = Warnings.add(acct, e.warn, e.blocked); const ans = Warnings.answer(e, r); if (i < CONFIG.lockAt) assert.match(ans.error, new RegExp(`warning ${i} of ${CONFIG.lockAt}`)); else assert.equal(ans.status, 403); assert.ok(!JSON.stringify(ans).includes('grumbo'), 'the blocked text is not sent back'); }
  }
  assert.equal(r.locked, true); assert.ok(Warnings.isLocked(acct));
  assert.ok(!r.ownerNote.message.includes('grumbo'), 'the owner note says who, not what');
  assert.equal(acct.warnings.length, CONFIG.lockAt, 'the record stays in the learner\'s own data');
  Warnings.unlock(acct);
  assert.equal(Warnings.isLocked(acct), false); assert.equal(Warnings.count(acct), 0);
  const owner = { id: 'o1', role: 'owner' };
  assert.equal(Warnings.add(owner, 'offensive', 'x').count, 0);
});

test('the own-key cap: 20 by default, the learner can set one, tasks stop at the cap', () => {
  const cap = new CostCap();
  assert.equal(cap.cap(), CONFIG.capDefault);
  cap.add(19.5); assert.doesNotThrow(() => cap.before());
  cap.add(0.6); assert.throws(() => cap.before(), e => e.status === 402 && e.code === 'own_cap');
  cap.setCap(50); assert.doesNotThrow(() => cap.before());
  assert.throws(() => cap.setCap(0), e => e.status === 400);
  assert.throws(() => cap.setCap(CONFIG.capMax + 1), e => e.status === 400);
  assert.match(MESSAGES.capWarning, /not responsible/);
});

test('eval: self-named AI crawlers get a plain no; people and the connector do not', () => {
  for (const ua of cases.bots) assert.deepEqual(botGuard({ path: '/api/lessons', userAgent: ua }), { status: 403, body: MESSAGES.bot }, ua);
  for (const ua of cases.people) assert.equal(botGuard({ path: '/api/lessons', userAgent: ua }), null, ua);
  assert.equal(botGuard({ path: '/oauth/authorize', userAgent: cases.bots[0] }), null);
  assert.match(robotsTxt(), /User-agent: ExampleAIBot\n[\s\S]*Disallow: \/\n\nUser-agent: \*/);
});

test('eval: the person check shows only on main pages, never inside a quiz, a test or the exam', () => {
  for (const p of cases.calm) assert.ok(calmPage(p), p);
  for (const p of cases.not_calm) assert.ok(!calmPage(p), p);
});

test('the person check: due inside a random span, stops a skipped check, passes, owner exempt, 0 = off', () => {
  const a = { id: 'u1', role: 'learner', checkedAt: ago(3) };
  assert.equal(PersonCheck.state(a).due, false, 'never before 0.75 of the span');
  a.checkedAt = ago(CONFIG.checkDays * 1.3);
  assert.deepEqual(PersonCheck.state(a), { due: true, hard: false });
  a.checkAsked = ago(2);
  assert.equal(PersonCheck.state(a).hard, true, 'skipped for more than a day');
  PersonCheck.passed(a);
  assert.deepEqual(PersonCheck.state(a), { due: false, hard: false });
  a.unusual = true; a.checkAsked = ago(0.1);
  assert.equal(PersonCheck.state(a).hard, true, 'an hour after unusual use');
  assert.equal(PersonCheck.failed().signedOut, true);
  assert.equal(PersonCheck.state({ id: 'o', role: 'owner', checkedAt: ago(90) }).due, false);
  assert.equal(PersonCheck.state({ id: 'x', role: 'learner', checkedAt: ago(90) }, 0).due, false);
});

test('owner data is sealed with the secret and opens only with it', async () => {
  const secret = 'an-invented-secret-for-tests';
  const sealed = await sealText(secret, 'month,revenue\n2026-12,100.00');
  assert.ok(sealed.startsWith('SEAL1.') && !sealed.includes('revenue'));
  assert.equal(await openText(secret, sealed), 'month,revenue\n2026-12,100.00');
  await assert.rejects(openText('another-invented-secret-000', sealed), e => e.status === 409);
  await assert.rejects(openText('', sealed), e => e.status === 409);
  assert.equal(await sealText('', 'plain'), 'plain');
});
