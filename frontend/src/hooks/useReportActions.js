import { useState } from 'react';
import { reportsApi } from '../api/reports';

export default function useReportActions(state) {
  const [pending, setPending] = useState('');
  const [message, setMessage] = useState('');
  const { selected, rows, busy, requestId, setRows, setSelected, setDocuments, setError } = state;
  async function remove(document) {
    if (busy || pending) return;
    const id = ++requestId.current;
    setPending('delete'); setError(''); setMessage('');
    try {
      await reportsApi.remove(document.id);
      if (requestId.current !== id) return;
      setDocuments((items) => items.filter((item) => item.id !== document.id));
      if (selected?.id === document.id) { setSelected(null); setRows([]); }
      setMessage('کارنامه و اطلاعات ذخیره‌شدهٔ مربوط به آن حذف شدند.');
    } catch (error) { if (requestId.current === id) setError(error.message); }
    finally { if (requestId.current === id) setPending(''); }
  }
  async function confirm(metadata) {
    if (!selected || busy || pending) return;
    const id = ++requestId.current;
    setPending('confirm'); setError(''); setMessage('');
    try {
      await reportsApi.confirm(selected.id, { ...metadata, confirmed: true, rows });
      if (requestId.current !== id) return;
      setSelected((item) => ({ ...item, status: 'processed' }));
      setDocuments((items) => items.map((item) => item.id === selected.id ? { ...item, status: 'processed' } : item));
      setMessage('فقط درس‌هایی که تأیید کردی، در پایگاه داده ذخیره شدند.');
    } catch (error) { if (requestId.current === id) setError(error.message); }
    finally { if (requestId.current === id) setPending(''); }
  }
  function editRow(index, field, value) {
    if (busy || pending || selected?.status === 'processed') return;
    setRows((items) => items.map((row, position) => position === index ? { ...row, [field]: value } : row));
  }
  function removeRow(index) {
    if (!busy && !pending && selected?.status !== 'processed') setRows((items) => items.filter((_, position) => position !== index));
  }
  return { remove, confirm, editRow, removeRow, pending, message, setMessage };
}
