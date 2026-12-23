import { CircleAlert, CircleCheck } from 'lucide-react';

export default function Notice({ children, success = false }) {
  if (!children) return null;
  const Icon = success ? CircleCheck : CircleAlert;
  return <div className={`notice ${success ? 'notice-success' : ''}`} role={success ? 'status' : 'alert'}>
    <Icon size={19} /><span>{children}</span>
  </div>;
}
