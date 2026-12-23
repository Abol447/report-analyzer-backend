export const listFields = ['technical_skills', 'soft_skills', 'languages', 'certifications', 'interests', 'gained_skills'];
export function emptyCareer() {
  return { age: '', gender: '', location: '', highest_qualification: '', stream: '', current_academic_level: '',
    average_value: '', average_scale: '', technical_skills: '', soft_skills: '', languages: '', certifications: '',
    interests: '', gained_skills: '', preferred_work_style: '', work_type_interest: '', willing_to_relocate: '',
    past_jobs_internships: '', achievements: '', target_career_path: '' };
}
export function restoreCareerDraft(value) {
  return Object.fromEntries(Object.keys(emptyCareer()).map(key => [key,
    value && ['string', 'number'].includes(typeof value[key]) ? String(value[key]) : '']));
}
export function careerDraft(record) {
  return Object.fromEntries(Object.keys(emptyCareer()).map(key => [key,
    listFields.includes(key) ? record[key].join('\n') : record[key] ?? '']));
}
export function careerPayload(draft) {
  const result = { ...draft, confirmed: true, age: Number(draft.age), average_value: draft.average_value,
    average_scale: Number(draft.average_scale) };
  for (const key of listFields) result[key] = draft[key].split('\n').map(item => item.trim()).filter(Boolean);
  return result;
}
