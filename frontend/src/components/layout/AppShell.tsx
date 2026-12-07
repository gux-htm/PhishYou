import { Outlet } from 'react-router-dom';
import { useAuth } from '../../context/AuthContext';
import Header from './Header';
import Sidebar from './Sidebar';
import MobileNav from './MobileNav';
export default function AppShell() {
  const {session} = useAuth();
  return <div className="min-h-screen bg-[#0b111a] text-slate-200"><a href="#main-content" className="sr-only focus:not-sr-only focus:absolute focus:z-50 focus:bg-teal-300 focus:text-black focus:p-3">Skip to content</a><Sidebar/><div className="lg:ml-64 print:ml-0"><Header/><MobileNav/><main id="main-content" key={session?.user.id}><Outlet/></main></div></div>;
}
