function key(userId, kind) { return `report-analyzer:draft:${userId}:${kind}`; }

export function readDraft(userId, kind) {
  try { return JSON.parse(localStorage.getItem(key(userId, kind)) || 'null'); }
  catch { return null; }
}

export function writeDraft(userId, kind, value) {
  try { localStorage.setItem(key(userId, kind), JSON.stringify(value)); return true; }
  catch { return false; }
}

export function validQuizDraft(bank, draft) {
  if (!draft || draft.bank_version !== bank.version || !Array.isArray(draft.order)) return false;
  const expected = new Set(bank.categories.flatMap(category => category.questions.map(question => question.id)));
  if (draft.order.length !== expected.size || new Set(draft.order).size !== expected.size || draft.order.some(id => !expected.has(id))) return false;
  if (!Number.isInteger(draft.index) || draft.index < 0 || draft.index >= expected.size) return false;
  if (!['fa', 'en'].includes(draft.language) || typeof draft.attempt_id !== 'string' || !/^[0-9a-f]{8}(-[0-9a-f]{4}){3}-[0-9a-f]{12}$/i.test(draft.attempt_id)) return false;
  return draft.answers && typeof draft.answers === 'object' && !Array.isArray(draft.answers)
    && Object.entries(draft.answers).every(([id, value]) => expected.has(id) && Number.isInteger(value) && value >= 1 && value <= 5);
}
