import { BookOpen, TrendingUp, Trophy, CheckCheck } from 'lucide-react';
import { number, summarize } from '../../lib/format';

export default function StatsGrid({ rows }) {
  const stats = summarize(rows);
  const cards = [
    { label: 'درس‌های کارنامه', value: number(stats.count), unit: 'درس', icon: BookOpen, color: 'mint' },
    { label: 'میانگین وزنی نمره‌ها', value: number(stats.average, 2), unit: 'از ۲۰', icon: TrendingUp, color: 'blue' },
    { label: 'بالاترین نمره', value: number(stats.best, 2), unit: 'از ۲۰', icon: Trophy, color: 'amber' },
    { label: 'نمره‌های ۱۰ و بالاتر', value: number(stats.passed), unit: 'درس', icon: CheckCheck, color: 'purple' },
  ];
  return <section className="stats-grid" aria-label="خلاصه نمره‌ها">
    {cards.map(({ label, value, unit, icon: Icon, color }) => <article className="stat-card" key={label}>
      <div className="stat-top"><span>{label}</span><span className={`stat-icon ${color}`}><Icon size={20} /></span></div>
      <div className="stat-value">{value}<span>{unit}</span></div>
    </article>)}
  </section>;
}
