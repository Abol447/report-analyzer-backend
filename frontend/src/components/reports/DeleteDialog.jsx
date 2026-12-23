import { useEffect, useRef } from 'react';
import { Trash2 } from 'lucide-react';

export default function DeleteDialog({ document, onCancel, onConfirm }) {
  const dialog = useRef(null);
  useEffect(() => { dialog.current.showModal(); }, []);
  return <dialog ref={dialog} className="delete-dialog" aria-labelledby="delete-heading"
    onCancel={(event) => { event.preventDefault(); onCancel(); }}>
    <span className="delete-symbol"><Trash2 size={25} /></span>
    <h2 id="delete-heading">این کارنامه حذف شود؟</h2>
    <p className="delete-filename">{document.original_filename}</p>
    <p>تصویر کارنامه و درس‌های تأییدشدهٔ مربوط به آن حذف می‌شوند. این کار قابل بازگشت نیست.</p>
    <div className="dialog-actions">
      <button className="button button-secondary" autoFocus onClick={onCancel}>انصراف</button>
      <button className="button button-danger" onClick={onConfirm}>حذف کارنامه</button>
    </div>
  </dialog>;
}
