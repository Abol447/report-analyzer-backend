import test from 'node:test';
import assert from 'node:assert/strict';
import { summarize, number } from '../src/lib/format.js';

test('empty reports have no fabricated average or highest grade', () => {
  assert.deepEqual(summarize([]), { count: 0, average: null, best: null, passed: 0 });
  assert.equal(number(null), '—');
});

test('weighted averages exclude unreadable scores and default missing credits to one', () => {
  const summary = summarize([
    { score: 20, credits: 3 }, { score: 8, credits: 1 },
    { score: null, credits: 4 }, { score: 12, credits: null },
  ]);
  assert.equal(summary.count, 4);
  assert.equal(summary.average, 16);
  assert.equal(summary.best, 20);
  assert.equal(summary.passed, 2);
});
