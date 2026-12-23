import { CalendarDays } from 'lucide-react';
import { date } from '../../lib/format';
import { useAuth } from '../../context/AuthContext';

export default function DashboardHeader() {
  const { user } = useAuth();
  return <header className="dashboard-header" id="overview">
    <div className="breadcrumb">فضای شخصی <span>/</span> نمای کلی</div>
    <div className="heading-row"><div><h1>سلام، {user.full_name.split(' ')[0]} <span className="greeting-mark">✦</span></h1>
      <p>اینجا، تصویر روشن‌تری از مسیر یادگیری‌ات داشته باش.</p>
    </div><span className="date-chip"><CalendarDays size={17} />{date(new Date())}</span></div>
  </header>;
}
