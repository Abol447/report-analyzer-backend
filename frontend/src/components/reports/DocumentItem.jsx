import { FileImage, ScanLine, Trash2 } from 'lucide-react';
import { date } from '../../lib/format';

export default function DocumentItem({ document, selected, onOpen, onDelete, busy }) {
  return <div className={`document-item ${selected?.id === document.id ? 'selected' : ''}`}>
    <button className="document-open" disabled={busy || document.file_type === 'pdf'} onClick={() => onOpen(document)}>
      <span className="document-icon"><FileImage size={21} /></span>
      <span className="document-info"><strong>{document.original_filename}</strong>
        <span>{date(document.created_at)} · {document.status === 'processed' ? 'تأییدشده' : 'در انتظار تأیید'}</span>
        {document.file_type === 'pdf' && <span>استخراج PDF پشتیبانی نمی‌شود</span>}
      </span><ScanLine size={17} className="document-action" />
    </button>
    <button className="delete-document" disabled={busy} title="حذف کارنامه"
      aria-label={`حذف کارنامه ${document.original_filename}`} onClick={() => onDelete(document)}>
      <Trash2 size={18} />
    </button>
  </div>;
}
