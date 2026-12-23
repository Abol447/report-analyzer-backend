import { useRef, useState } from 'react';
import { UploadCloud, ImagePlus, LoaderCircle } from 'lucide-react';

export default function UploadCard({ onUpload, busy, disabled = busy }) {
  const input = useRef(null);
  const [dragging, setDragging] = useState(false);
  function choose(files) { if (!disabled && files?.[0]) onUpload(files[0]); }
  return <section className="panel upload-panel" id="upload">
    <div className="panel-heading"><span className="section-icon"><ImagePlus size={20} /></span>
      <div><h2>یک کارنامه، یک شروع تازه</h2><p>تصویر کارنامه‌ات را بارگذاری کن تا درس‌ها مرتب شوند.</p></div>
    </div>
    <div className={`dropzone ${dragging ? 'dragging' : ''} ${busy ? 'is-busy' : ''}`}
      onDragOver={(event) => { event.preventDefault(); setDragging(true); }}
      onDragLeave={() => setDragging(false)} onDrop={(event) => {
        event.preventDefault(); setDragging(false); choose(event.dataTransfer.files);
      }}>
      <span className="upload-symbol">{busy ? <LoaderCircle className="spin" size={31} /> : <UploadCloud size={31} />}</span>
      <h3>{busy ? 'در حال خواندن کارنامه…' : 'تصویر کارنامه را اینجا رها کن'}</h3>
      <p>{busy ? 'استخراج نمره‌ها ممکن است چند لحظه طول بکشد.' : 'یا از فایل‌های دستگاهت انتخاب کن'}</p>
      <input ref={input} type="file" accept=".png,.jpg,.jpeg,.jfif" className="visually-hidden"
        aria-label="انتخاب تصویر کارنامه" disabled={disabled}
        onChange={(event) => { choose(event.target.files); event.target.value = ''; }} />
      <button className="button button-primary" disabled={disabled} onClick={() => input.current.click()}>
        <ImagePlus size={18} />انتخاب تصویر
      </button>
      <span className="upload-formats">PNG، JPG و JPEG · حداکثر ۱۰ مگابایت</span>
    </div>
  </section>;
}
