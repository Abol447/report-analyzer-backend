import { useState } from 'react';
import AuthForm from '../components/auth/AuthForm';
import AuthStory from '../components/auth/AuthStory';
import Brand from '../components/ui/Brand';
import Notice from '../components/ui/Notice';
import { useAuth } from '../context/AuthContext';

export default function AuthPage() {
  const [mode, setMode] = useState('login');
  const [message, setMessage] = useState('');
  const { sessionError } = useAuth();
  const signup = mode === 'register';
  return <main className="auth-page">
    <section className="auth-content">
      <div className="mobile-brand"><Brand /></div>
      <div className="auth-card">
        <span className="eyebrow">شروع یک مسیر روشن</span>
        <h2>{signup ? 'حساب خودت را بساز' : 'خوش برگشتی!'}</h2>
        <p className="section-description">{signup ? 'فقط چند قدم تا فضای شخصی کارنامه‌هایت فاصله داری.' : 'برای دیدن کارنامه‌ها و ادامهٔ مسیر، وارد حساب خودت شو.'}</p>
        <div className="auth-tabs" role="tablist" aria-label="انتخاب ورود یا ثبت‌نام">
          {[['login', 'ورود'], ['register', 'ثبت‌نام']].map(([value, label]) =>
            <button key={value} role="tab" aria-selected={mode === value}
              className={mode === value ? 'active' : ''} onClick={() => { setMode(value); setMessage(''); }}>
              {label}
            </button>)}
        </div>
        <Notice success>{message}</Notice>
        <Notice>{sessionError}</Notice>
        <AuthForm key={mode} mode={mode} onRegistered={() => {
          setMode('login'); setMessage('حساب شما ساخته شد. حالا با ایمیل و رمز عبورتان وارد شوید.');
        }} />
      </div>
      <footer className="auth-footer">با تمرکز روی یادگیری، برای آینده‌ای روشن‌تر.</footer>
    </section>
    <AuthStory />
  </main>;
}
