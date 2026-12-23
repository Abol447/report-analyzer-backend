import { ChartNoAxesCombined } from 'lucide-react';

export default function Brand({ light = false }) {
  return <div className={`brand ${light ? 'brand-light' : ''}`}>
    <span className="brand-symbol"><ChartNoAxesCombined size={25} strokeWidth={2.2} /></span>
    <span>کارنامه‌یار<span className="brand-caption">نگاهی روشن به مسیر یادگیری</span></span>
  </div>;
}
