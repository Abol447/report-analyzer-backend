import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { readDraft, writeDraft, validQuizDraft } from '../src/lib/draftStore.js';

const bank = JSON.parse(readFileSync(new URL('../../app/data/assessments/riasec_v2.json', import.meta.url), 'utf8'));
function draft() {
  return { bank_version: bank.version, order: bank.categories.flatMap(group => group.questions.map(question => question.id)).reverse(),
    answers: { R01: 5, I03: 2 }, index: 7, language: 'en', attempt_id: '63924c6e-2135-4e16-9e48-c8f1ec751973' };
}
test('resuming retains shuffled order, current question and five-point answers; caches are per user', () => {
  const data = new Map();
  globalThis.localStorage = { getItem: key => data.get(key) ?? null, setItem: (key, value) => data.set(key, value) };
  const original = draft();
  assert.equal(writeDraft(1, 'riasec', original), true);
  assert.deepEqual(readDraft(1, 'riasec'), original);
  assert.equal(validQuizDraft(bank, readDraft(1, 'riasec')), true);
  assert.equal(readDraft(2, 'riasec'), null);
  assert.equal(writeDraft(1, 'career', { draft: { stream: 'مهندسی' }, field: 'stream' }), true);
  assert.equal(readDraft(1, 'career').field, 'stream');
});
test('corrupt, outdated or invalid quiz drafts cannot be resumed', () => {
  assert.equal(validQuizDraft(bank, null), false);
  assert.equal(validQuizDraft(bank, { ...draft(), bank_version: '1.0.0' }), false);
  assert.equal(validQuizDraft(bank, { ...draft(), order: Array(60).fill('R01') }), false);
  assert.equal(validQuizDraft(bank, { ...draft(), index: 60 }), false);
  assert.equal(validQuizDraft(bank, { ...draft(), answers: { R01: true } }), false);
  assert.equal(validQuizDraft(bank, { ...draft(), answers: { Z01: 3 } }), false);
  globalThis.localStorage = { getItem: () => 'invalid json', setItem: () => { throw new Error('full'); } };
  assert.equal(readDraft(1, 'riasec'), null);
  assert.equal(writeDraft(1, 'riasec', draft()), false);
});
