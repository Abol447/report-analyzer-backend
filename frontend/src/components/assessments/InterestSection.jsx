import { ClipboardList, ArrowLeft } from 'lucide-react';

export default function InterestSection() {
  return <section className="interest-panel interest-start" id="interests">
    <span className="eyebrow"><ClipboardList size={18} />شناخت علاقه‌های شغلی</span>
    <h2>آزمون هالند · RIASEC</h2>
    <p>۶۰ فعالیت با پاسخ‌های پنج‌حالته؛ میزان علاقهٔ خود را به هر فعالیت مشخص کنید.</p>
    <p>اگر آزمون را نیمه‌کاره گذاشته‌اید، از همان سؤال ادامه می‌دهید. متن فارسی و انگلیسی در دسترس است.</p>
    <a className="button button-primary" href="#/assessment/riasec">شروع / ادامهٔ آزمون<ArrowLeft size={18} /></a>
  </section>;
}
