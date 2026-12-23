export default function InterestResults({ result, language }) {
  return <section className="interest-results" aria-label="نتیجهٔ علاقه‌های شغلی">
    <h3>نتیجهٔ پاسخ‌های شما</h3><p>مجموع پاسخ‌های پنج‌حالته؛ امتیاز هر دسته بین ۱۰ و ۵۰ است.</p>
    <div className="interest-score-grid">{result.scores.map(score => <div key={score.category}>
      <div><strong>{score.category} · {score.title[language]}</strong><span dir="ltr">{score.score} / {score.maximum}</span></div>
      <meter min={score.minimum} max={score.maximum} value={score.score} aria-label={`${score.title[language]}: ${score.score} از ${score.maximum}`} />
    </div>)}</div>
    {result.ranking[0]?.categories.length === 6 ? <p>امتیاز همهٔ دسته‌ها برابر است؛ علاقهٔ غالب مشخصی تعیین نمی‌شود.</p>
      : result.ranking.length > 0 ? <p className="interest-leading">بیشترین علاقه: <bdi dir="ltr">{result.ranking[0].categories.join('، ')}</bdi>
      {result.ranking[0].categories.length > 1 && ' (امتیاز برابر)'}</p>
      : <p>تمام پاسخ‌ها «اصلاً دوست ندارم» بوده‌اند؛ دستهٔ غالبی تعیین نمی‌شود.</p>}
    <details><summary>مرور پاسخ تک‌تک سؤال‌ها ({result.answers.length} سؤال)</summary>
      <ol className="interest-review">{result.answers.map(answer => <li key={answer.question_id}>
        <span className="interest-question-id">{answer.question_id}</span>
        <span lang={language} dir={language === 'fa' ? 'rtl' : 'ltr'}>{answer.text[language]}</span>
        <strong>{result.response_options.find(option => option.value === answer.value)?.label[language]}</strong>
      </li>)}</ol>
    </details>
  </section>;
}
