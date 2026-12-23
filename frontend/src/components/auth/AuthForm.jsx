import { useState } from 'react';
import { LoaderCircle, LockKeyhole } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import AuthField from './AuthField';
import Notice from '../ui/Notice';

export default function AuthForm({ mode, onRegistered }) {
  const { login, register } = useAuth();
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);
  const signup = mode === 'register';
  async function submit(event) {
    event.preventDefault();
    const data = Object.fromEntries(new FormData(event.currentTarget));
    setError('');
    if (signup && data.password !== data.confirm) {
      setError('رمز عبور و تکرار آن یکسان نیستند.'); return;
    }
    if (signup && data.full_name.trim().length < 3) {
      setError('نام و نام خانوادگی باید حداقل ۳ حرف باشد.'); return;
    }
    setBusy(true);
    try {
      const credentials = { email: data.email.trim(), password: data.password };
      if (signup) {
        await register({ ...credentials, full_name: data.full_name.trim() });
        onRegistered();
      } else await login(credentials);
    } catch (failure) { setError(failure.message); }
    finally { setBusy(false); }
  }
  return <form onSubmit={submit} className="auth-form">
    <Notice>{error}</Notice>
    <fieldset disabled={busy}>
      {signup && <AuthField label="نام و نام خانوادگی" name="full_name" placeholder="مثلاً سارا احمدی"
        autoComplete="name" minLength={3} maxLength={150} required />}
      <AuthField label="ایمیل" name="email" type="email" placeholder="you@example.com"
        autoComplete="email" dir="ltr" maxLength={255} required />
      <AuthField label="رمز عبور" name="password" type="password" placeholder="حداقل ۸ کاراکتر"
        autoComplete={signup ? 'new-password' : 'current-password'} minLength={8} maxLength={128} required />
      {signup && <AuthField label="تکرار رمز عبور" name="confirm" type="password"
        autoComplete="new-password" minLength={8} maxLength={128} required />}
      <button className="button button-primary auth-submit" type="submit">
        {busy ? <LoaderCircle className="spin" size={19} /> : <LockKeyhole size={18} />}
        {busy ? 'لطفاً صبر کنید…' : signup ? 'ساخت حساب کاربری' : 'ورود به حساب'}
      </button>
    </fieldset>
    <p className="auth-hint">اطلاعات حساب و کارنامه‌های شما در فضای شخصی‌تان نگهداری می‌شود.</p>
  </form>;
}
