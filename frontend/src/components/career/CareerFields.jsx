import CareerField from './CareerField';

const groups = [
  ['اطلاعات فردی', [
    ['age', 'سن', { type: 'number', min: 15, max: 90 }],
    ['gender', 'جنسیت', { options: [['Male', 'مرد'], ['Female', 'زن'], ['Other', 'سایر']] }],
    ['location', 'محل زندگی', { maxLength: 255 }],
  ]],
  ['اطلاعات تحصیلی', [
    ['highest_qualification', 'بالاترین مدرک', { options: [['High School', 'دیپلم'], ['Associate', 'کاردانی'], ["Bachelor's", 'کارشناسی'], ["Master's", 'کارشناسی ارشد'], ['PhD', 'دکتری']] }],
    ['stream', 'رشتهٔ تحصیلی', { maxLength: 255 }],
    ['current_academic_level', 'مقطع یا وضعیت تحصیلی فعلی', { maxLength: 255 }],
    ['average_scale', 'مقیاس معدل', { options: [['4', 'از ۴'], ['20', 'از ۲۰'], ['100', 'از ۱۰۰']] }],
    ['average_value', 'معدل یا درصد', { type: 'number', min: 0, step: '.01' }],
  ]],
  ['مهارت‌ها و علاقه‌مندی‌ها', [
    ['technical_skills', 'مهارت‌های فنی'], ['soft_skills', 'مهارت‌های فردی'], ['languages', 'زبان‌ها'],
    ['certifications', 'گواهی‌نامه‌ها', { optional: true }], ['interests', 'حوزه‌های مورد علاقه'],
    ['gained_skills', 'مهارت‌های کسب‌شده در تجربه‌های قبلی', { optional: true }],
  ].map(([name, label, props]) => [name, label, { multiline: true, maxLength: 20000, placeholder: 'هر مورد را در یک خط جدا بنویسید', ...props }])],
  ['ترجیحات کاری', [
    ['preferred_work_style', 'شیوهٔ کار', { options: [['Remote', 'دورکاری'], ['Hybrid', 'ترکیبی'], ['On-site', 'حضوری']] }],
    ['work_type_interest', 'نوع همکاری', { options: [['Full-time', 'تمام‌وقت'], ['Part-time', 'پاره‌وقت'], ['Freelance', 'فریلنس'], ['Internship', 'کارآموزی']] }],
    ['willing_to_relocate', 'تمایل به جابه‌جایی محل زندگی', { options: [['Yes', 'بله'], ['No', 'خیر'], ['Maybe', 'شاید']] }],
    ['target_career_path', 'مسیر شغلی مورد نظر شما', { maxLength: 500 }],
  ]],
  ['تجربه‌ها و دستاوردها', [
    ['past_jobs_internships', 'شغل‌ها و کارآموزی‌های قبلی', { multiline: true, optional: true, maxLength: 10000 }],
    ['achievements', 'دستاوردها', { multiline: true, optional: true, maxLength: 10000 }],
  ]],
];

export default function CareerFields({ draft, onChange }) {
  return groups.map(([title, fields], index) => <fieldset className="career-group" key={title}>
    <legend><span>{index + 1}</span>{title}</legend>
    {index === 2 && <p>هر مورد را در یک خط وارد کنید؛ نام گواهی‌نامه را کامل بنویسید.</p>}
    <div className="career-grid">{fields.map(([name, label, props]) => <CareerField key={name}
      name={name} label={label} value={draft[name]} onChange={onChange} {...props}
      {...(name === 'average_value' ? { max: draft.average_scale || 100 } : {})} />)}</div>
  </fieldset>);
}
