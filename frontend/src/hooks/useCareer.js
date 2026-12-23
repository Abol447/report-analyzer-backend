import { useEffect, useRef, useState } from 'react';
import { request } from '../api/client';
import { emptyCareer, careerDraft, careerPayload, restoreCareerDraft } from '../lib/career';
import { useAuth } from '../context/AuthContext';
import { readDraft, writeDraft } from '../lib/draftStore';

export default function useCareer() {
  const { user } = useAuth();
  const cached = useRef(readDraft(user.id, 'career'));
  const [draft, setDraft] = useState(() => restoreCareerDraft(cached.current?.draft));
  const [assessment, setAssessment] = useState(null);
  const field = useRef(cached.current?.field);
  const restored = useRef(false);
  const [history, setHistory] = useState([]);
  const [selected, setSelected] = useState(null);
  const [busy, setBusy] = useState(true);
  const [error, setError] = useState('');
  const [message, setMessage] = useState('');
  const [confirmed, setConfirmed] = useState(false);
  useEffect(() => { let alive = true;
    async function load() {
      const [rows, latest] = await Promise.all([request('/career/submissions'), request('/assessments/riasec/latest')]);
      const record = rows.length ? await request(`/career/submissions/${rows[0].id}`) : null;
      if (alive) { setHistory(rows); setAssessment(latest.result);
        if (record) { setSelected(record); if (!cached.current?.draft) setDraft(careerDraft(record)); }
      }
    }
    load().catch(e => { if (alive) setError(e.message); }).finally(() => { if (alive) setBusy(false); });
    return () => { alive = false; };
  }, []);
  useEffect(() => {
    if (busy || restored.current) return;
    restored.current = true;
    if (field.current) document.getElementById(`career-${field.current}`)?.focus();
  }, [busy]);
  function rememberField(name) {
    if (!Object.hasOwn(emptyCareer(), name)) return;
    field.current = name;
    if (!writeDraft(user.id, 'career', { draft, field: name })) setError('مرورگر اجازهٔ نگهداری پیش‌نویس را نمی‌دهد.');
  }
  async function run(action) {
    setBusy(true); setError(''); setMessage('');
    try { await action(); } catch (e) { setError(e.message); } finally { setBusy(false); }
  }
  function change(name, value) {
    const updated = { ...draft, [name]: value };
    setDraft(updated); setConfirmed(false); setMessage('');
    if (!writeDraft(user.id, 'career', { draft: updated, field: name })) setError('مرورگر اجازهٔ نگهداری پیش‌نویس را نمی‌دهد.');
  }
  function save(event) {
    event.preventDefault();
    if (!confirmed || busy || !assessment) return;
    run(async () => {
      const record = await request('/career/submissions', { method: 'POST', body: { ...careerPayload(draft), assessment_id: assessment.assessment_id } });
      setSelected(record); setDraft(careerDraft(record)); setConfirmed(false);
      setHistory(previous => [{ id: record.id, revision: record.revision, confirmed_at: record.confirmed_at, assessment_id: record.assessment_id }, ...previous]);
      writeDraft(user.id, 'career', { draft: careerDraft(record), field: field.current });
      setMessage(`نسخهٔ ${record.revision} تأیید و ذخیره شد. خروجی اکسل به‌روز است.`);
    });
  }
  function open(id) {
    run(async () => { const record = await request(`/career/submissions/${id}`);
      setSelected(record); setDraft(careerDraft(record)); setConfirmed(false);
      writeDraft(user.id, 'career', { draft: careerDraft(record), field: field.current });
    });
  }
  function download() {
    run(async () => {
      const blob = await request('/career/export', { blob: true });
      const url = URL.createObjectURL(blob); const link = document.createElement('a');
      link.href = url; link.download = 'Career_Dataset.xlsx'; link.click();
      setTimeout(() => URL.revokeObjectURL(url), 1000);
    });
  }
  return { draft, history, selected, busy, error, message, confirmed, setConfirmed, change, save, open, download, assessment, rememberField };
}
