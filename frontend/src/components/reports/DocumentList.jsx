import { FileImage, LoaderCircle } from 'lucide-react';
import { number } from '../../lib/format';
import DocumentItem from './DocumentItem';

export default function DocumentList({ documents, selected, onOpen, onDelete, busy, loading }) {
  return <section className="panel documents-panel">
    <div className="panel-title"><h2>کارنامه‌های من</h2><span className="count-badge">{number(documents.length)}</span></div>
    <p className="panel-subtitle">کارنامه‌ای را برای مشاهدهٔ درس‌ها انتخاب کن.</p>
    {loading ? <p className="small-empty"><LoaderCircle className="spin" size={22} />در حال دریافت…</p>
      : !documents.length ? <div className="document-empty"><FileImage size={38} strokeWidth={1.3} />
        <strong>اولین کارنامه‌ات را اضافه کن</strong><p>کارنامه‌های بارگذاری‌شده اینجا نمایش داده می‌شوند.</p>
      </div> : <div className="document-list">{documents.map((document) => <DocumentItem key={document.id}
        document={document} selected={selected} onOpen={onOpen} onDelete={onDelete} busy={busy} />)}</div>}
    <div className="document-note">برای نتیجهٔ بهتر، عکس کامل و خوانا از جدول نمره‌ها بارگذاری کن.</div>
  </section>;
}
