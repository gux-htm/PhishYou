import { useAuth } from '../../context/AuthContext';
import { Badge, Button, ErrorNotice, useMutation } from '../common/TrainingUI';
export default function Header() {
  const {session, logout} = useAuth(); const mutation = useMutation(); if (!session) return null;
  return <header className="border-b border-slate-800 bg-[#101822] px-4 sm:px-8 py-4 print:hidden"><div className="flex flex-wrap justify-between items-center gap-3"><div><p className="font-semibold text-white">{session.organization.name}</p><p className="text-xs text-slate-400 mt-1">{session.user.name} · {session.user.role}</p></div><div className="flex items-center gap-3">{session.organization.demo && <Badge>Fictional demo organization</Badge>}<Button tone="secondary" disabled={mutation.busy} onClick={() => mutation.run(logout)}>Sign out</Button></div></div><ErrorNotice message={mutation.error}/></header>;
}
