export default function InterestQuestion({ question, value, options, language, onAnswer }) {
  const other = language === 'fa' ? 'en' : 'fa';
  return <fieldset className={`interest-question ${Number.isInteger(value) ? 'answered' : ''}`}>
    <legend><span className="interest-question-id">{question.id}</span>
      <span lang={language} dir={language === 'fa' ? 'rtl' : 'ltr'}>{question.text[language]}</span>
    </legend>
    <p lang={other} dir={other === 'fa' ? 'rtl' : 'ltr'}>{question.text[other]}</p>
    <div className="interest-options">{options.map(choice => <label key={choice.value}>
      <input type="radio" name={`interest-${question.id}`} checked={value === choice.value}
        onChange={() => onAnswer(question.id, choice.value)} />
      {choice.label[language]}
    </label>)}</div>
  </fieldset>;
}
