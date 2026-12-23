import { useEffect, useState } from 'react';
import { request } from '../api/client';
import { assessmentPayload, assessmentProgress, shuffledQuestions } from '../lib/interestAssessment';
import { readDraft, writeDraft, validQuizDraft } from '../lib/draftStore';
import { useAuth } from '../context/AuthContext';

export default function useInterestAssessment() {
  const { user } = useAuth();
  const [attemptId, setAttemptId] = useState(null);
  const [bank, setBank] = useState(null);
  const [answers, setAnswers] = useState({});
  const [questions, setQuestions] = useState([]);
  const [index, setIndex] = useState(0);
  const [language, setLanguage] = useState('fa');
  const [result, setResult] = useState(null);
  const [error, setError] = useState('');
  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [confirmed, setConfirmed] = useState(false);
  const [retry, setRetry] = useState(0);
  useEffect(() => {
    let active = true;
    setLoading(true); setError('');
    Promise.all([request('/assessments/riasec/questions'), request('/assessments/riasec/latest')]).then(([data, latest]) => {
      if (!active) return;
      const cached = readDraft(user.id, 'riasec');
      setBank(data);
      if (validQuizDraft(data, cached)) {
        const byId = Object.fromEntries(data.categories.flatMap(category => category.questions.map(question => [question.id, question])));
        setQuestions(cached.order.map(id => byId[id])); setAnswers(cached.answers);
        setIndex(cached.index); setLanguage(cached.language); setAttemptId(cached.attempt_id);
        setResult(cached.result && latest.result ? latest.result : null);
      } else {
        setQuestions(shuffledQuestions(data)); setIndex(0); setAttemptId(crypto.randomUUID());
        setAnswers(latest.result ? Object.fromEntries(latest.result.answers.map(answer => [answer.question_id, answer.value])) : {});
        if (latest.result) setIndex(59);
        setResult(latest.result);
      }
    })
      .catch(e => { if (active) setError(e.message); }).finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [retry, user.id]);
  useEffect(() => {
    if (!bank || loading || !attemptId) return;
    if (!writeDraft(user.id, 'riasec', { bank_version: bank.version, order: questions.map(question => question.id),
      answers, index, language, attempt_id: attemptId, result })) setError('مرورگر اجازهٔ نگهداری پیش‌نویس را نمی‌دهد.');
  }, [bank, loading, questions, answers, index, language, attemptId, result, user.id]);
  function answer(id, value) {
    setAnswers(previous => ({ ...previous, [id]: value })); setConfirmed(false); setResult(null); setError('');
  }
  async function submit(event) {
    event.preventDefault();
    if (!bank || busy || !confirmed) return;
    setError('');
    try {
      const payload = assessmentPayload(bank, answers, attemptId);
      setBusy(true);
      setResult(await request('/assessments/riasec/evaluate', { method: 'POST', body: payload }));
      setConfirmed(false);
    } catch (e) { setError(e.message); } finally { setBusy(false); }
  }
  function restart() {
    setQuestions(shuffledQuestions(bank)); setAnswers({}); setIndex(0); setResult(null);
    setAttemptId(crypto.randomUUID()); setConfirmed(false); setError('');
  }
  return { bank, answers, questions, index, setIndex, language, setLanguage, result, error, loading, busy,
    confirmed, setConfirmed, answer, submit, restart, reload: () => setRetry(value => value + 1),
    completed: bank ? assessmentProgress(bank, answers) : 0 };
}
