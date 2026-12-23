import { useState } from 'react';
import { Eye, EyeOff } from 'lucide-react';

export default function AuthField({ label, name, type = 'text', ...props }) {
  const [visible, setVisible] = useState(false);
  const password = type === 'password';
  return <div className="form-field">
    <label htmlFor={name}>{label}</label>
    <div className="input-wrap">
      <input id={name} name={name} type={password && visible ? 'text' : type} {...props} />
      {password && <button className="password-toggle" type="button"
        aria-label={visible ? 'پنهان کردن رمز عبور' : 'نمایش رمز عبور'}
        aria-pressed={visible} onClick={() => setVisible(!visible)}>
        {visible ? <EyeOff size={19} /> : <Eye size={19} />}
      </button>}
    </div>
  </div>;
}
