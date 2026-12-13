import { useEffect, useState } from 'react';
import useNetwork from './hooks/useNetwork';
import NetworkTopology from './components/NetworkTopology';
import DeviceTable from './components/DevicesTable';
import TrafficChart from './components/TrafficChart';
import PacketTable from './components/PacketTable';
import IntrusionAlerts from './components/IntrusionAlerts';
import InvestigationPage from './pages/InvestigationPage';
import { ShieldCheck, Activity, Network, Database, ShieldAlert, Wifi, LayoutDashboard, Cpu, FileText, List, Menu } from 'lucide-react';

const pages = [['Overview','/',LayoutDashboard],['Devices','/devices',Cpu],['Network topology','/topology',Network],['Traffic analytics','/traffic',Activity],['Intrusion alerts','/alerts',ShieldAlert],['Investigations','/investigations',FileText],['Packet inspection','/packets',List]];
function Dashboard() {
  const {data, connected} = useNetwork();
  const [path,setPath] = useState(window.location.pathname);
  const [clock,setClock] = useState(new Date());
  const [menu,setMenu] = useState(false);
  useEffect(()=>{const tick=setInterval(()=>setClock(new Date()),1000); const pop=()=>setPath(window.location.pathname); window.addEventListener('popstate',pop); return ()=>{clearInterval(tick);window.removeEventListener('popstate',pop);};},[]);
  const s=data.statistics ?? {};
  const live=connected && s.connected;
  const active=data.devices.filter(d=>d.active && d.status==='INTRUSION').length;
  const cards=[['Total packets',(s.total_packets??0).toLocaleString(),Activity],['Data transferred',`${((s.total_bytes??0)/1024).toFixed(2)} KB`,Database],['Discovered devices',s.discovered_devices??0,Network],['Active devices',s.active_devices??0,Wifi],['Packets / sec',s.packets_per_second??0,Activity],['Recorded alerts',s.total_intrusions??0,ShieldAlert]];
  const navigate=(e,p)=>{if(e.ctrlKey||e.metaKey||e.shiftKey||e.altKey||e.button!==0)return;e.preventDefault();window.history.pushState({},'',p);setPath(p);setMenu(false);window.scrollTo(0,0);};
  const topology=<NetworkTopology devices={data.devices} packets={data.packets} compact={path==='/'} />;
  const alerts=<IntrusionAlerts alerts={data.alerts} devices={data.devices} investigations={path==='/investigations'} compact={path==='/'} />;
  const title=pages.find(p=>p[1]===path)?.[0]??'Overview';
  return <div className="shell">
    <aside className={`sidebar ${menu?'sidebar-open':''}`}>
      <div className="brand"><ShieldCheck size={32}/><div><strong>IoTGuard <span>IDS</span></strong><small>NETWORK SECURITY</small></div></div>
      <div className="nav-label">WORKSPACE</div>
      <nav>{pages.map(([label,p,Icon])=><a key={p} href={p} onClick={e=>navigate(e,p)} aria-current={path===p?'page':undefined} className={path===p?'selected':''}><Icon size={19}/>{label}{p==='/alerts'&&active>0&&<span className="nav-count">{active}</span>}</a>)}</nav>
      <div className="sidebar-bottom"><div className="nav-label">SYSTEM STATUS</div><div className="status-line"><span className={`dot ${connected?'ok':''}`}/> Dashboard connection</div><div className="status-line"><span className={`dot ${live?'ok':''}`}/> Packet capture</div><div className="lab-label">GNS3 · Local lab environment</div></div>
    </aside>
    <div className="workspace"><header className="topbar"><div className="flex items-center gap-3"><button className="mobile-menu" onClick={()=>setMenu(!menu)} aria-label="Toggle navigation"><Menu/></button><span>Security workspace</span><span className="text-slate-600">/</span><strong>{title}</strong></div><div className="header-right"><span className={`connection ${live?'online':''}`}><span className={`dot ${live?'ok':''}`}/>{live?'Capture connected':'Capture disconnected'}</span><time>{clock.toLocaleTimeString()}</time></div></header>
    <main className="workspace-content"><div className="page-heading"><div><h1>{path==='/'?'Network overview':title}</h1><p>{path==='/'?'Real-time visibility into your IoT network and security events.':'IoTGuard network monitoring and security analysis.'}</p></div><span className="live-label"><span className={`dot ${live?'ok':''}`}/>{live?'LIVE MONITORING':'OFFLINE'}</span></div>
    {path==='/'?<><div className="metrics">{cards.map(([label,value,Icon],i)=><div className="metric" key={label}><div className="metric-label">{label}<Icon size={17} className={i===5?'text-red-400':'text-teal-400'}/></div><strong className={i===5?'text-red-400':''}>{value}</strong></div>)}</div><div className="overview-grid">{topology}<TrafficChart history={data.traffic_history} compact/></div>{alerts}</>:path==='/devices'?<DeviceTable devices={data.devices}/>:path==='/topology'?topology:path==='/traffic'?<TrafficChart history={data.traffic_history}/>:path==='/packets'?<PacketTable packets={data.packets}/>:path==='/alerts'||path==='/investigations'?alerts:<p>Page not found. <a href="/">Return to overview</a></p>}
    </main></div></div>;
}
export default function App(){const match=window.location.pathname.match(/^\/investigation\/(\d+)\/?$/);return match?<InvestigationPage eventId={match[1]}/>:<Dashboard/>;}
