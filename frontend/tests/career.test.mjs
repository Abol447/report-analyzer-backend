import test from 'node:test';
import assert from 'node:assert/strict';
import { emptyCareer, careerDraft, careerPayload } from '../src/lib/career.js';

test('career form serializes separate list entries without splitting certificate titles', () => {
  const draft = { ...emptyCareer(), age: '23', average_value: '17.5', average_scale: '20',
    technical_skills: 'Python\n SQL \n\n', certifications: 'Certificate, Level 2\nIELTS 7.5' };
  const payload = careerPayload(draft);
  assert.deepEqual(payload.technical_skills, ['Python', 'SQL']);
  assert.deepEqual(payload.certifications, ['Certificate, Level 2', 'IELTS 7.5']);
  assert.equal(payload.age, 23); assert.equal(payload.average_scale, 20);
  assert.equal(payload.confirmed, true);
});
test('editing a saved version excludes server identifiers and keeps all form fields', () => {
  const payload = careerPayload(emptyCareer());
  const draft = careerDraft({ ...payload, id: 17, revision: 3, confirmed_at: '2026-11-24', languages: ['فارسی', 'English'] });
  assert.equal(draft.languages, 'فارسی\nEnglish');
  assert.equal('id' in draft, false); assert.equal('confirmed' in draft, false);
  assert.equal(Object.keys(draft).length, 20);
});
