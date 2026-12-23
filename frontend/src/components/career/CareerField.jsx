export default function CareerField({ name, label, value, onChange, options, optional, multiline, ...props }) {
  const common = { id: `career-${name}`, 'aria-label': label, name, value, onChange: e => onChange(name, e.target.value), required: !optional, ...props };
  return <label className={`career-field ${multiline ? 'career-wide' : ''}`} htmlFor={common.id}>
    <span>{label}{optional && <small> (اختیاری)</small>}</span>
    {options ? <select {...common}><option value="">انتخاب کنید</option>
      {options.map(([value, text]) => <option key={value} value={value}>{text}</option>)}
    </select> : multiline ? <textarea {...common} rows={3} /> : <input {...common} />}
  </label>;
}
