import { Check, ScanLine, Sparkles } from 'lucide-react';
import Brand from '../ui/Brand';

export default function AuthStory() {
  return <aside className="auth-story">
    <Brand light />
    <div className="story-copy">
      <span className="eyebrow light-eyebrow"><Sparkles size={16} /> یک قدم نزدیک‌تر به شناخت مسیرت</span>
      <h1>پشت هر نمره،<br />یک مسیر تازه است<span>.</span></h1>
      <p>کارنامه‌ات را همراه بیاور. درس‌ها و نمره‌ها را یک‌جا ببین و برای قدم بعدی، روشن‌تر تصمیم بگیر.</p>
    </div>
    <div className="story-visual" aria-hidden="true">
      <div className="visual-label"><ScanLine size={19} /> از تصویر کارنامه، تا یک نگاه روشن</div>
      <div className="visual-chart">
        {[42, 68, 51, 82, 65, 94].map((height, index) => <div key={index} style={{ '--bar-height': `${height}%` }} />)}
        <span className="chart-guide" /><span className="chart-guide second" />
      </div>
      <div className="visual-footer"><span className="visual-check"><Check size={17} /></span> هر درس، در جای خودش</div>
    </div>
    <div className="story-bottom"><span>فضای منظم برای یادگیری بهتر</span><span>کارنامه‌یار</span></div>
  </aside>;
}
