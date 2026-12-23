import { useEffect, useRef, useState } from 'react';
import { reportsApi } from '../api/reports';
import useReportActions from './useReportActions';

export default function useReports() {
  const [documents, setDocuments] = useState([]);
  const [rows, setRows] = useState([]);
  const [selected, setSelected] = useState(null);
  const [loadingList, setLoadingList] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState('');
  const requestId = useRef(0);
  const actions = useReportActions({ selected, rows, busy, requestId, setRows, setSelected, setDocuments, setError });
  useEffect(() => {
    let active = true;
    reportsApi.list().then((data) => { if (active) setDocuments(data); })
      .catch((failure) => { if (active) setError(failure.message); })
      .finally(() => { if (active) setLoadingList(false); });
    return () => { active = false; requestId.current += 1; };
  }, []);
  async function extract(document, id) {
    setSelected(document); setRows([]); actions.setMessage('');
    const data = document.status === 'processed'
      ? await reportsApi.confirmed(document.id) : await reportsApi.extract(document.id);
    if (requestId.current === id) setRows(data);
  }
  async function open(document) {
    if (busy || actions.pending) return;
    const id = ++requestId.current;
    setBusy(true); setError('');
    try { await extract(document, id); }
    catch (failure) { if (requestId.current === id) setError(failure.message); }
    finally { if (requestId.current === id) setBusy(false); }
  }
  async function upload(file) {
    if (busy || actions.pending) return;
    if (!file || !/\.(png|jpe?g|jfif)$/i.test(file.name)) {
      setError('یک تصویر PNG، JPG یا JPEG انتخاب کنید.'); return;
    }
    if (file.size > 10 * 1024 * 1024) { setError('حداکثر حجم تصویر ۱۰ مگابایت است.'); return; }
    const id = ++requestId.current;
    setBusy(true); setError('');
    try {
      const document = await reportsApi.upload(file);
      if (requestId.current !== id) return;
      setDocuments((previous) => [document, ...previous]);
      await extract(document, id);
    } catch (failure) { if (requestId.current === id) setError(failure.message); }
    finally { if (requestId.current === id) setBusy(false); }
  }
  return { documents, rows, selected, busy, error, loadingList, open, upload, ...actions };
}
