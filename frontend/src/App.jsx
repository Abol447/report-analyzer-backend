import { useAuth } from './context/AuthContext';
import AuthPage from './pages/AuthPage';
import DashboardPage from './pages/DashboardPage';
import Brand from './components/ui/Brand';
import { useEffect, useState } from 'react';
import InterestAssessmentPage from './pages/InterestAssessmentPage';

export default function App() {
  const { user, loading } = useAuth();
  const [hash, setHash] = useState(window.location.hash);
  useEffect(() => {
    const changed = () => { setHash(window.location.hash); window.scrollTo(0, 0); };
    window.addEventListener('hashchange', changed);
    return () => window.removeEventListener('hashchange', changed);
  }, []);
  if (loading) return <main className="app-loading"><Brand /><p>در حال آماده‌سازی فضای شما…</p></main>;
  if (!user) return <AuthPage />;
  return hash === '#/assessment/riasec' ? <InterestAssessmentPage /> : <DashboardPage />;
}
