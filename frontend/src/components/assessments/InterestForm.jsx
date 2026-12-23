import InterestQuestion from './InterestQuestion';

export default function InterestForm({ assessment }) {
  const { bank, answers, questions, index, language, busy, completed, confirmed } = assessment;
  const current = questions[index];
  const last = index === questions.length - 1;
  return <form onSubmit={assessment.submit}>
    <fieldset disabled={busy}>
      <div className="interest-category-heading"><h2>سؤال {index + 1} از {questions.length}</h2></div>
      <InterestQuestion question={current} value={answers[current.id]} options={bank.response_options}
        language={language} onAnswer={assessment.answer} />
      <div className="interest-navigation"><button type="button" className="button interest-secondary"
        disabled={index === 0} onClick={() => assessment.setIndex(index - 1)}>سؤال قبلی</button>
        <span>هر سؤال یک پاسخ دارد.</span>
        {!last && <button type="button" className="button button-primary"
          disabled={!Number.isInteger(answers[current.id])} onClick={() => assessment.setIndex(index + 1)}>سؤال بعدی</button>}
      </div>
      {last && <div className="interest-submit"><label><input type="checkbox" checked={confirmed}
        onChange={event => assessment.setConfirmed(event.target.checked)} />
        پاسخ‌ها را بررسی کرده‌ام و ارسال آن‌ها برای محاسبهٔ نتیجه را تأیید می‌کنم.</label>
        <p>پاسخ داده‌شده: {completed} از ۶۰. پیش‌نویس در همین حساب و مرورگر حفظ می‌شود؛ تأیید نهایی، نتیجه را در حساب شما ذخیره می‌کند.</p>
        <button className="button button-primary" disabled={busy || !confirmed || completed !== 60}>
          {busy ? 'در حال محاسبه…' : 'ارسال پاسخ‌ها و نمایش نتیجه'}</button>
      </div>}
    </fieldset>
  </form>;
}
