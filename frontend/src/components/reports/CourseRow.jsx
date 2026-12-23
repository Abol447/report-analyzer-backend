import { BookOpen, X } from 'lucide-react';
import { number } from '../../lib/format';

export default function CourseRow({ row, index, editable, disabled, onEdit, onRemove }) {
  const numeric = (field, value) => onEdit(index, field, value === '' ? null : Number(value));
  if (editable) return <tr>
    <td><div className="draft-name"><input value={row.subject_name || ''} placeholder="نام درس را اصلاح کن"
      aria-label={`نام درس ردیف ${index + 1}`} disabled={disabled}
      onChange={(event) => onEdit(index, 'subject_name', event.target.value)} />
      <button type="button" disabled={disabled} title="حذف ردیف از پیش‌نویس"
        aria-label={`حذف ردیف ${index + 1} از پیش‌نویس`} onClick={() => onRemove(index)}><X size={17} /></button>
    </div></td>
    <td><input className="draft-number" type="number" min="1" step="1" value={row.credits ?? ''}
      aria-label={`واحد ردیف ${index + 1}`} disabled={disabled} onChange={(event) => numeric('credits', event.target.value)} /></td>
    <td><input className="draft-number" type="number" min="0" max="20" step="0.01" value={row.score ?? ''}
      aria-label={`نمره ردیف ${index + 1}`} disabled={disabled} onChange={(event) => numeric('score', event.target.value)} /></td>
  </tr>;
  return <tr><td><span className="course-icon"><BookOpen size={16} /></span>{row.subject_name || 'خوانده نشد'}</td>
    <td>{number(row.credits || 1)}</td>
    <td><span className={`score-badge ${row.score == null ? 'unread' : row.score < 10 ? 'low' : 'good'}`}>{number(row.score, 2)}</span></td>
  </tr>;
}
