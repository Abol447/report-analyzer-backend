import Brand from '../components/ui/Brand';
import Notice from '../components/ui/Notice';
import InterestForm from '../components/assessments/InterestForm';
import InterestResults from '../components/assessments/InterestResults';
import useInterestAssessment from '../hooks/useInterestAssessment';

export default function InterestAssessmentPage() {
  const assessment = useInterestAssessment();
  const { bank, loading, error, result, language } = assessment;
  return <main className="assessment-page">
    <header className="assessment-page-header"><Brand /><a href="#interests">بازگشت به داشبورد</a></header>
    <section className="interest-panel">
      <header className="interest-heading"><div><span className="eyebrow">شناخت علاقه‌های شغلی</span>
        <h1>آزمون هالند · RIASEC</h1><p>۶۰ سؤال · ترتیب تصادفی · پاسخ‌های پنج‌حالته</p></div>
        <label>زبان اصلی سؤال‌ها<select value={language} onChange={event => assessment.setLanguage(event.target.value)}>
          <option value="fa">فارسی</option><option value="en">English</option>
        </select></label>
      </header>
      <Notice>{error}</Notice>
      {loading && <p role="status">در حال آماده‌سازی سؤال‌ها…</p>}
      {!loading && !bank && <button className="button interest-secondary" onClick={assessment.reload}>تلاش دوباره</button>}
      {bank && <>
        <p className="interest-introduction" lang={language} dir={language === 'fa' ? 'rtl' : 'ltr'}>{bank.instructions[language]}</p>
        <div className="interest-progress"><span>پاسخ داده‌شده: <bdi dir="ltr">{assessment.completed} / 60</bdi></span>
          <progress value={assessment.completed} max="60" aria-label="تعداد سؤال‌های پاسخ‌داده‌شده" /></div>
        {result ? <InterestResults result={result} language={language} /> : <InterestForm assessment={assessment} />}
        {result && <div className="interest-navigation"><a href="#career" className="button button-primary">ادامه و ذخیرهٔ نهایی پروفایل</a>
          <button type="button" className="button interest-secondary" onClick={assessment.restart}>آزمون جدید</button></div>}
        <details className="interest-source"><summary>منبع سؤال‌ها و وضعیت ترجمه</summary>
          <p>متن انگلیسی از تصویر برگهٔ ارسالی منتقل شده است. فارسی و قالب پنج‌حالته اقتباس پروژه و اعتبارسنجی‌نشده‌اند. نسخه: {bank.version}</p>
          <p lang="en" dir="ltr">{bank.source.attribution}</p>
          <a href={bank.source.reference_url} target="_blank" rel="noreferrer">معرفی ابزار O*NET®</a>{' · '}
          <a href={bank.source.license_url} target="_blank" rel="noreferrer">مجوز محتوا</a>
        </details>
      </>}
    </section>
  </main>;
}
