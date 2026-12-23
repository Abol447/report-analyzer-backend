import { BriefcaseBusiness, Download, Save } from 'lucide-react';
import CareerFields from './CareerFields';
import Notice from '../ui/Notice';
import useCareer from '../../hooks/useCareer';

export default function CareerSection() {
  const career = useCareer();
  return <section id="career" className="career-panel">
    <header className="career-heading"><div><span className="eyebrow"><BriefcaseBusiness size={18} />مسیر آینده</span>
      <h2>پروفایل تحصیلی و شغلی</h2><p>مهارت‌ها و هدف‌هایتان را کنار اطلاعات تحصیلی ثبت کنید.</p></div>
      <button type="button" className="button career-export" onClick={career.download}
        disabled={career.busy || !career.history[0]?.assessment_id}><Download size={18} />اکسل آخرین نسخه</button>
    </header>
    <Notice>{career.error}</Notice><Notice success>{career.message}</Notice>
    {!career.busy && !career.assessment && <Notice>برای ذخیرهٔ نهایی، ابتدا <a href="#/assessment/riasec">آزمون را تکمیل و تأیید کنید</a>. اطلاعات نیمه‌کاره در همین مرورگر حفظ می‌شود.</Notice>}
    {career.assessment && <Notice success>آزمون تکمیل شده است. ذخیرهٔ نهایی و اکسل شامل پاسخ‌های آزمون خواهد بود.</Notice>}
    {career.history.length > 0 && <div className="career-history"><label htmlFor="career-history">نسخه‌های تأییدشده</label>
      <select id="career-history" value={career.selected?.id || ''} disabled={career.busy}
        onChange={event => career.open(event.target.value)}>
        {career.history.map(row => <option key={row.id} value={row.id}>نسخهٔ {row.revision} — {new Date(`${row.confirmed_at}Z`).toLocaleDateString('fa-IR')}</option>)}
      </select><small>ویرایش فرم، پس از تأیید یک نسخهٔ جدید می‌سازد. اکسل همیشه آخرین نسخه را دارد.</small></div>}
    <form onSubmit={career.save} onFocusCapture={event => career.rememberField(event.target.name)}><fieldset disabled={career.busy}>
      <CareerFields draft={career.draft} onChange={career.change} />
      <div className="career-confirm"><label><input type="checkbox" checked={career.confirmed}
        onChange={event => career.setConfirmed(event.target.checked)} required />
        اطلاعات بالا را بررسی کرده‌ام و ثبت آن را تأیید می‌کنم.</label>
        <p>پیش‌نویس در همین حساب و مرورگر حفظ می‌شود. ثبت نهایی پس از تکمیل آزمون و تأیید شما انجام می‌شود.</p>
        <button className="button button-primary" disabled={career.busy || !career.confirmed || !career.assessment}>
          <Save size={18} />{career.busy ? 'در حال انجام…' : 'تأیید و ثبت نسخهٔ جدید'}</button>
      </div>
    </fieldset></form>
  </section>;
}
