import { NavLink } from 'react-router-dom';
import { ShieldCheck } from 'lucide-react';
import { useAuth } from '../../context/AuthContext';
import { navigation } from './navigation';
export default function Sidebar() {
  const {session} = useAuth(); if (!session) return null;
  return <aside className="hidden lg:flex fixed inset-y-0 left-0 w-64 flex-col border-r border-slate-800 bg-[#0d141e] print:hidden"><div className="p-6 flex gap-3 items-center text-xl font-bold text-white"><ShieldCheck className="text-teal-300"/>PhishYou</div><p className="px-6 pb-4 text-xs uppercase tracking-widest text-slate-500">Training workspace</p><nav aria-label="Primary" className="flex-1 overflow-y-auto px-3 space-y-1">{navigation.filter(n => n.roles.includes(session.user.role)).map(n => <NavLink key={n.path} to={n.path} className={({isActive}) => `flex items-center gap-3 px-4 py-2.5 rounded-lg text-sm ${isActive ? 'bg-teal-300/10 text-teal-200' : 'text-slate-400 hover:text-white hover:bg-white/5'}`}><n.icon size={17}/>{n.label}</NavLink>)}</nav><div className="p-6 text-xs text-slate-500 border-t border-slate-800">Consent-based training<br/>Offline core · Optional trainer AI</div></aside>;
}
