import { useLocation, useNavigate } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import { inputClass } from '../common/TrainingUI';
import { navigation } from './navigation';
export default function MobileNav() {
  const {session} = useAuth(); const location = useLocation(); const navigate = useNavigate();
  if (!session) return null;
  const items = navigation.filter(n => n.roles.includes(session.user.role));
  const selected = items.find(n => location.pathname === n.path || location.pathname.startsWith(n.path + '/'))?.path || '';
  return <nav aria-label="Mobile navigation" className="lg:hidden px-4 pt-4 print:hidden"><label className="text-xs text-slate-400">Navigate<select aria-label="Navigate" className={inputClass} value={selected} onChange={e => navigate(e.target.value)}><option value="" disabled>Select a page</option>{items.map(n => <option key={n.path} value={n.path}>{n.label}</option>)}</select></label></nav>;
}
