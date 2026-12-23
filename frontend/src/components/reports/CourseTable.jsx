import { BookOpen, Search, LoaderCircle } from 'lucide-react';
import { useState } from 'react';
import { number } from '../../lib/format';
import CourseRow from './CourseRow';
import ConfirmPanel from './ConfirmPanel';

export default function CourseTable({ rows, selected, busy, pending, onEdit, onRemove, onConfirm }) {
  const [search, setSearch] = useState('');
  const shown = rows.map((row, index) => ({ row, index }))
    .filter(({ row }) => (row.subject_name || '').includes(search.trim()));
  const confirmed = selected?.status === 'processed';
  return <section className="panel courses-panel" id="courses" aria-busy={busy}>
    <div className="table-toolbar"><div><h2>درس‌ها، در یک نگاه <span className="count-badge">{number(rows.length)} درس</span></h2>
      <p>{selected ? selected.original_filename : 'بعد از انتخاب کارنامه، درس‌ها در این جدول نمایش داده می‌شوند.'}</p>
    </div><label className="search-input"><Search size={18} />
      <input value={search} onChange={(event) => setSearch(event.target.value)} placeholder="جست‌وجوی نام درس…" aria-label="جست‌وجوی درس" />
    </label></div>
    <div className="table-scroll"><table><thead><tr><th>نام درس</th><th>تعداد واحد</th><th>نمره</th></tr></thead>
      <tbody>{!busy && shown.map(({ row, index }) => <CourseRow key={index} row={row} index={index}
        editable={!confirmed} disabled={Boolean(pending)} onEdit={onEdit} onRemove={onRemove} />)}</tbody>
    </table></div>
    {busy ? <div className="table-empty" role="status"><LoaderCircle className="spin" size={34} /><h3>نمره‌ها در راه‌اند…</h3><p>داریم تصویر را به جدول درس‌ها تبدیل می‌کنیم.</p></div>
      : !shown.length && <div className="table-empty"><BookOpen size={36} strokeWidth={1.3} />
        <h3>{rows.length ? 'درسی با این نام پیدا نشد' : 'جدول درس‌ها منتظر کارنامهٔ توست'}</h3>
        <p>{rows.length ? 'عبارت دیگری را جست‌وجو کن.' : 'با بارگذاری اولین تصویر، این بخش جان می‌گیرد.'}</p>
      </div>}
    {!busy && rows.length > 0 && <ConfirmPanel key={selected?.id} rows={rows} confirmed={confirmed}
      pending={pending} onConfirm={onConfirm} />}
    <div className="table-footnote">نمره‌ها از تصویر خوانده می‌شوند؛ پیش از استفاده، آن‌ها را با اصل کارنامه مقایسه کن. واحدِ درج‌نشده، ۱ در نظر گرفته می‌شود.</div>
  </section>;
}
