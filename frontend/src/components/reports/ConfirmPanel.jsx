import { useState } from 'react';
import { CheckCheck, LoaderCircle } from 'lucide-react';

export default function ConfirmPanel({ rows, confirmed, pending, onConfirm }) {
  const [accepted, setAccepted] = useState(false);
  const [period, setPeriod] = useState('annual');
  const valid = rows.length > 0 && rows.every((row) => row.subject_name?.trim()
    && Number.isInteger(row.credits) && row.credits > 0
    && row.score != null && Number.isFinite(row.score) && row.score >= 0 && row.score <= 20);
  if (confirmed) return <div className="confirmed-banner"><CheckCheck size={21} />
    این درس‌ها با تأیید شما در پایگاه داده ذخیره شده‌اند.
  </div>;
  function submit(event) {
    event.preventDefault();
    if (!accepted || !valid || pending) return;
    const data = new FormData(event.currentTarget);
    onConfirm({ period_type: period, academic_year: data.get('academic_year') || null,
      semester: period === 'semester' ? Number(data.get('semester')) : null });
  }
  return <form className="confirm-panel" onSubmit={submit}>
    <strong>پیش‌نویس؛ هنوز هیچ درسی ذخیره نشده است</strong>
    <p>نام‌ها، واحدها و نمره‌ها را در جدول اصلاح کن. ردیف‌های اضافی را حذف کن و سپس تأیید کن.</p>
    <div className="review-metadata">
      <label>نوع کارنامه<select value={period} disabled={pending} onChange={(event) => setPeriod(event.target.value)}>
        <option value="annual">سالانه</option><option value="semester">نوبتی</option>
      </select></label>
      {period === 'semester' && <label>نوبت<select name="semester" disabled={pending}><option value="1">اول</option><option value="2">دوم</option></select></label>}
      <label>سال تحصیلی (اختیاری)<input name="academic_year" dir="ltr" placeholder="1404-1405"
        pattern="[0-9۰-۹]{4}-[0-9۰-۹]{4}" disabled={pending} /></label>
    </div>
    <div className="confirm-actions"><label className="review-check"><input type="checkbox" required
      checked={accepted} disabled={pending} onChange={(event) => setAccepted(event.target.checked)} />
      درس‌ها و نمره‌ها را با اصل کارنامه بررسی کرده‌ام.
    </label><button className="button button-primary" type="submit" disabled={!accepted || !valid || pending}>
      {pending === 'confirm' ? <LoaderCircle size={18} className="spin" /> : <CheckCheck size={18} />}
      {pending === 'confirm' ? 'در حال ذخیره…' : 'تأیید و ذخیره درس‌ها'}
    </button></div>
    {!valid && <p className="review-warning">برای تأیید، نام و نمرهٔ همهٔ ردیف‌ها را تکمیل کن؛ نمره باید بین ۰ و ۲۰ و واحد، عدد صحیح مثبت باشد.</p>}
  </form>;
}
