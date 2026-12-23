import { LayoutDashboard, BookOpen, LogOut, ScanLine, ShieldCheck } from 'lucide-react';
import Brand from '../ui/Brand';
import { useAuth } from '../../context/AuthContext';

export default function Sidebar() {
  const { user, logout } = useAuth();
  return <aside className="sidebar">
    <Brand light />
    <span className="nav-label">فضای کاری</span>
    <nav aria-label="منوی اصلی">
      <a href="#overview" className="nav-link active"><LayoutDashboard size={19} />نمای کلی<span className="nav-dot" /></a>
      <a href="#upload" className="nav-link"><ScanLine size={19} />بارگذاری کارنامه</a>
      <a href="#courses" className="nav-link"><BookOpen size={19} />جدول درس‌ها</a>
      <a href="#career" className="nav-link"><BookOpen size={19} />پروفایل تحصیلی و شغلی</a>
      <a href="#interests" className="nav-link"><BookOpen size={19} />آزمون علاقه‌های شغلی</a>
    </nav>
    <div className="sidebar-tip"><ShieldCheck size={22} /><strong>فضای شخصی شما</strong>
      <p>کارنامه‌های این بخش فقط به حساب شما تعلق دارند.</p>
    </div>
    <div className="sidebar-user"><span className="avatar">{user.full_name.slice(0, 1)}</span>
      <div><strong>{user.full_name}</strong><span>حساب کاربری</span></div>
      <button title="خروج از حساب" aria-label="خروج از حساب" onClick={logout}><LogOut size={19} /></button>
    </div>
  </aside>;
}
