import test from 'node:test';
import assert from 'node:assert/strict';
import { tokenStore } from '../src/api/tokenStore.js';

function storage() {
  const values = new Map();
  return { getItem: (key) => values.get(key) ?? null,
    setItem: (key, value) => values.set(key, String(value)), removeItem: (key) => values.delete(key) };
}

test('login survives closing a tab and logout removes the persistent token', () => {
  globalThis.localStorage = storage();
  globalThis.sessionStorage = storage();
  tokenStore.set('test-session');
  globalThis.sessionStorage = storage();
  assert.equal(tokenStore.get(), 'test-session');
  tokenStore.clear();
  assert.equal(tokenStore.get(), null);
});

test('existing tab sessions migrate without requiring immediate sign-in', () => {
  globalThis.localStorage = storage();
  globalThis.sessionStorage = storage();
  sessionStorage.setItem('report-token', 'legacy-session');
  assert.equal(tokenStore.get(), 'legacy-session');
  assert.equal(localStorage.getItem('report-token'), 'legacy-session');
  assert.equal(sessionStorage.getItem('report-token'), null);
  tokenStore.clear();
});
