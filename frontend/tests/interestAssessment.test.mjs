import test from 'node:test';
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { assessmentPayload, assessmentProgress, shuffledQuestions } from '../src/lib/interestAssessment.js';

const bank = JSON.parse(readFileSync(new URL('../../app/data/assessments/riasec_v2.json', import.meta.url), 'utf8'));
const questions = bank.categories.flatMap(category => category.questions);

test('only explicit five-point answers count toward completion', () => {
  assert.equal(assessmentProgress(bank, {}), 0);
  assert.equal(assessmentProgress(bank, { R01: 1 }), 1);
  assert.equal(assessmentProgress(bank, { R01: null, R02: '3', R03: false, R04: 6 }), 0);
  assert.throws(() => assessmentPayload(bank, { R01: 5 }), /۶۰/);
});

test('each of the sixty answers is sent with its stable identifier and bank version', () => {
  const answers = Object.fromEntries(questions.map(question => [question.id, 1]));
  answers.C10 = 5; answers.extra = 3;
  const payload = assessmentPayload(bank, answers);
  assert.equal(payload.bank_version, '2.0.0');
  assert.equal(payload.confirmed, true);
  assert.equal(payload.answers.length, 60);
  assert.deepEqual(payload.answers[0], { question_id: 'R01', value: 1 });
  assert.deepEqual(payload.answers.at(-1), { question_id: 'C10', value: 5 });
});

test('shuffle mixes all sixty unique questions without changing the source or answer identities', () => {
  const before = JSON.stringify(bank);
  const shuffled = shuffledQuestions(bank, () => 0);
  const second = shuffledQuestions(bank, () => .5);
  assert.equal(shuffled.length, 60);
  assert.equal(new Set(shuffled.map(question => question.id)).size, 60);
  assert.deepEqual(shuffled.map(question => question.id).sort(), questions.map(question => question.id).sort());
  assert.notDeepEqual(shuffled.map(question => question.id), questions.map(question => question.id));
  assert.notDeepEqual(shuffled.map(question => question.id), second.map(question => question.id));
  assert.equal(JSON.stringify(bank), before);
});
