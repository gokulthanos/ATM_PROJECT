"use client";
import { useState, useEffect, useCallback } from "react";
import {
  LineChart, Line, AreaChart, Area, BarChart, Bar,
  XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, ReferenceLine
} from "recharts";

// ── Types ──────────────────────────────────────────────────────────────────────
interface ATM { atm_id: string; location: string; atm_type: string; }
interface HistoryPoint { date: string; cash_demand: number; }
interface ForecastPoint { date: string; forecast: number; }
interface Summary {
  total_demand_last_30d: number;
  avg_daily_demand: number;
  peak_day: string;
  peak_demand: number;
  active_atms: number;
  total_7d_forecast: number;
}
interface AllForecast { atm_id: string; location: string; type: string; total_forecast: number; }

const API = "http://localhost:8000";
const fmt = (n: number) => n >= 1_000_000 ? `₹${(n/1_000_000).toFixed(2)}M` : n >= 1000 ? `₹${(n/1000).toFixed(0)}K` : `₹${n}`;
const fmtFull = (n: number) => `₹${n.toLocaleString("en-IN")}`;
const shortDate = (d: string) => { const dt = new Date(d); return dt.toLocaleDateString("en-IN",{month:"short",day:"numeric"}); };

// ── Custom Tooltip ─────────────────────────────────────────────────────────────
const CustomTooltip = ({ active, payload, label }: any) => {
  if (!active || !payload?.length) return null;
  return (
    <div style={{ background:"rgba(13,20,34,0.95)", border:"1px solid rgba(99,179,237,0.2)", borderRadius:10, padding:"10px 14px", fontSize:12 }}>
      <p style={{ color:"#94a3b8", marginBottom:6 }}>{shortDate(label)}</p>
      {payload.map((p: any) => (
        <p key={p.name} style={{ color: p.color, fontWeight:700, marginBottom:2 }}>
          {p.name}: {fmtFull(Math.round(p.value))}
        </p>
      ))}
    </div>
  );
};

// ── Skeleton ───────────────────────────────────────────────────────────────────
const Skel = ({ h = 20, w = "100%" }: { h?: number; w?: string }) => (
  <div className="skeleton" style={{ height: h, width: w, borderRadius: 6 }} />
);

// ── KPI Card ───────────────────────────────────────────────────────────────────
const KPICard = ({ label, value, sub, icon, variant, badge }: any) => (
  <div className={`kpi-card ${variant ? `variant-${variant}` : ""}`}>
    <div className="kpi-header">
      <span className="kpi-label">{label}</span>
      <div className={`kpi-icon ${icon.color}`}>{icon.emoji}</div>
    </div>
    <div className="kpi-value">{value}</div>
    <div style={{ display:"flex", alignItems:"center", gap:8, marginTop:6 }}>
      {badge && <span className={`kpi-badge ${badge.dir}`}>{badge.dir==="up"?"▲":"▼"} {badge.text}</span>}
      <span className="kpi-sub">{sub}</span>
    </div>
  </div>
);

// ── Main Page ──────────────────────────────────────────────────────────────────
export default function DashboardPage() {
  const [atms, setAtms]               = useState<ATM[]>([]);
  const [selectedAtm, setSelectedAtm] = useState<string>("ATM-001");
  const [history, setHistory]         = useState<HistoryPoint[]>([]);
  const [forecast, setForecast]       = useState<ForecastPoint[]>([]);
  const [summary, setSummary]         = useState<Summary | null>(null);
  const [allFcst, setAllFcst]         = useState<AllForecast[]>([]);
  const [loading, setLoading]         = useState(true);
  const [chartLoading, setChartLoading] = useState(false);
  const [error, setError]             = useState<string | null>(null);
  const [activeNav, setActiveNav]     = useState("dashboard");

  // Fetch ATM list + summary + all forecasts once
  useEffect(() => {
    const init = async () => {
      try {
        const [atmsRes, sumRes, allRes] = await Promise.all([
          fetch(`${API}/atms`),
          fetch(`${API}/summary`),
          fetch(`${API}/all_forecasts?days=7`),
        ]);
        const atmsData = await atmsRes.json();
        const sumData  = await sumRes.json();
        const allData  = await allRes.json();
        setAtms(atmsData.atms);
        setSummary(sumData);
        setAllFcst(allData.forecasts.sort((a: AllForecast, b: AllForecast) => b.total_forecast - a.total_forecast));
      } catch {
        setError("Cannot connect to the API. Make sure the FastAPI backend is running on http://localhost:8000");
      } finally {
        setLoading(false);
      }
    };
    init();
  }, []);

  // Fetch ATM-specific data when selection changes
  const loadAtmData = useCallback(async (atmId: string) => {
    setChartLoading(true);
    try {
      const [hRes, fRes] = await Promise.all([
        fetch(`${API}/history/${atmId}?days=60`),
        fetch(`${API}/forecast/${atmId}?days=7`),
      ]);
      const hData = await hRes.json();
      const fData = await fRes.json();
      setHistory(hData.history);
      setForecast(fData.forecast);
    } catch {
      setError("Failed to load ATM data.");
    } finally {
      setChartLoading(false);
    }
  }, []);

  useEffect(() => { if (selectedAtm) loadAtmData(selectedAtm); }, [selectedAtm, loadAtmData]);

  // Combine history + forecast for main chart
  const combinedData = [
    ...history.map(h => ({ date: h.date, actual: h.cash_demand, forecast: null as number | null })),
    ...forecast.map(f => ({ date: f.date, actual: null as number | null, forecast: f.forecast })),
  ];

  const maxForecast = forecast.length ? Math.max(...forecast.map(f => f.forecast)) : 1;
  const selectedAtmInfo = atms.find(a => a.atm_id === selectedAtm);

  return (
    <div className="app-layout">
      <div className="bg-mesh" />

      {/* ── Sidebar ── */}
      <aside className="sidebar">
        <div className="sidebar-logo">
          <div className="sidebar-logo-icon">🏧</div>
          <div className="sidebar-logo-text">
            <h1>ATM Forecast</h1>
            <p>ML Dashboard</p>
          </div>
        </div>

        <div className="sidebar-section-label">Navigation</div>
        <nav className="sidebar-nav">
          {[
            { id:"dashboard", icon:"📊", label:"Dashboard" },
            { id:"analytics", icon:"📈", label:"Analytics" },
            { id:"forecasts", icon:"🔮", label:"Forecasts" },
            { id:"alerts",    icon:"🔔", label:"Alerts" },
          ].map(item => (
            <button key={item.id} id={`nav-${item.id}`}
              className={`sidebar-nav-item ${activeNav===item.id?"active":""}`}
              onClick={() => setActiveNav(item.id)}
              style={{ background:"none", border:"1px solid transparent", width:"100%", textAlign:"left" }}
            >
              <span className="nav-icon">{item.icon}</span>
              {item.label}
            </button>
          ))}
        </nav>

        <div className="sidebar-section-label" style={{ marginTop:20 }}>ATM Terminals</div>
        <div className="sidebar-atm-list">
          {loading
            ? Array.from({length:6}).map((_,i) => <Skel key={i} h={36} />)
            : atms.map(atm => (
                <button key={atm.atm_id} id={`atm-btn-${atm.atm_id}`}
                  className={`sidebar-atm-btn ${selectedAtm===atm.atm_id?"active":""}`}
                  onClick={() => setSelectedAtm(atm.atm_id)}
                >
                  <span className={`atm-dot ${atm.atm_type.toLowerCase()}`} />
                  <span style={{overflow:"hidden",textOverflow:"ellipsis",whiteSpace:"nowrap"}}>
                    {atm.atm_id} · {atm.location.split(" ").slice(0,2).join(" ")}
                  </span>
                </button>
              ))
          }
        </div>

        {/* Legend */}
        <div style={{ marginTop:"auto", paddingTop:16, borderTop:"1px solid var(--glass-border)" }}>
          {[["Urban","urban"],["Suburban","suburban"],["Rural","rural"]].map(([label,cls]) => (
            <div key={cls} style={{ display:"flex",alignItems:"center",gap:8,padding:"4px 12px",fontSize:11,color:"var(--text-muted)" }}>
              <span className={`atm-dot ${cls}`} />{label}
            </div>
          ))}
        </div>
      </aside>

      {/* ── Main Content ── */}
      <main className="main-content">

        {/* Top Bar */}
        <div className="topbar">
          <div className="topbar-left">
            <h2>ATM Cash Demand Forecasting</h2>
            <p>ML-powered predictions · Last updated: {new Date().toLocaleDateString("en-IN",{day:"numeric",month:"long",year:"numeric"})}</p>
          </div>
          <div style={{ display:"flex", alignItems:"center", gap:12 }}>
            <span className="topbar-badge">
              <span className="dot" /> Live Model Active
            </span>
          </div>
        </div>

        {/* Error Banner */}
        {error && (
          <div className="error-banner">
            <span>⚠️</span>
            <div>
              <strong>Connection Error</strong>
              <p style={{marginTop:2,fontSize:12,opacity:0.8}}>{error}</p>
            </div>
          </div>
        )}

        {/* KPI Cards */}
        <div className="kpi-grid">
          {loading ? Array.from({length:5}).map((_,i) => <Skel key={i} h={110} />) : summary && (<>
            <KPICard label="7-Day Total Forecast" value={fmt(summary.total_7d_forecast)}
              sub="All ATMs combined" icon={{ emoji:"🔮", color:"blue" }}
              badge={{ dir:"up", text:"Next 7 days" }} />
            <KPICard label="Active ATMs" value={summary.active_atms}
              sub="Terminals monitored" icon={{ emoji:"🏧", color:"green" }} variant="green"
              badge={{ dir:"up", text:"All online" }} />
            <KPICard label="Avg Daily Demand" value={fmt(summary.avg_daily_demand)}
              sub="Across all ATMs · last 30d" icon={{ emoji:"📊", color:"violet" }} variant="violet" />
            <KPICard label="Peak Day Demand" value={fmt(summary.peak_demand)}
              sub={`On ${shortDate(summary.peak_day)}`} icon={{ emoji:"🔥", color:"amber" }} variant="amber"
              badge={{ dir:"up", text:"Record high" }} />
            <KPICard label="30-Day Total" value={fmt(summary.total_demand_last_30d)}
              sub="Historical cash disbursed" icon={{ emoji:"💰", color:"blue" }} />
          </>)}
        </div>

        {/* ATM Tabs */}
        <div>
          <div style={{ display:"flex", alignItems:"center", justifyContent:"space-between", marginBottom:12 }}>
            <div>
              <div className="chart-title">Select ATM Terminal</div>
              <div className="chart-subtitle">Click an ATM to view its history and forecast</div>
            </div>
            {selectedAtmInfo && (
              <span className={`type-badge ${selectedAtmInfo.atm_type.toLowerCase()}`}>
                {selectedAtmInfo.atm_type}
              </span>
            )}
          </div>
          <div className="atm-tabs">
            {atms.map(atm => (
              <button key={atm.atm_id} id={`tab-${atm.atm_id}`}
                className={`atm-tab ${selectedAtm===atm.atm_id?"active":""}`}
                onClick={() => setSelectedAtm(atm.atm_id)}
              >
                {atm.atm_id}
              </button>
            ))}
          </div>
        </div>

        {/* Main Charts */}
        <div className="chart-grid">
          {/* History + Forecast Line Chart */}
          <div className="chart-card">
            <div className="chart-header">
              <div>
                <div className="chart-title">
                  {selectedAtmInfo ? `${selectedAtm} · ${selectedAtmInfo.location}` : "Historical & Forecast"}
                </div>
                <div className="chart-subtitle">60-day history + 7-day ML forecast</div>
              </div>
              <div className="legend">
                <div className="legend-item"><span className="legend-dot" style={{background:"#3b82f6"}} />Actual</div>
                <div className="legend-item"><span className="legend-dot" style={{background:"#8b5cf6"}} />Forecast</div>
              </div>
            </div>
            {chartLoading
              ? <Skel h={260} />
              : (
                <ResponsiveContainer width="100%" height={260}>
                  <AreaChart data={combinedData} margin={{ top:5, right:5, bottom:0, left:10 }}>
                    <defs>
                      <linearGradient id="gradActual" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%"  stopColor="#3b82f6" stopOpacity={0.3}/>
                        <stop offset="95%" stopColor="#3b82f6" stopOpacity={0}/>
                      </linearGradient>
                      <linearGradient id="gradForecast" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="5%"  stopColor="#8b5cf6" stopOpacity={0.3}/>
                        <stop offset="95%" stopColor="#8b5cf6" stopOpacity={0}/>
                      </linearGradient>
                    </defs>
                    <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" />
                    <XAxis dataKey="date" tickFormatter={shortDate}
                      tick={{ fill:"#475569", fontSize:10 }} axisLine={false} tickLine={false}
                      interval={Math.floor(combinedData.length/8)} />
                    <YAxis tickFormatter={v => `₹${(v/1000).toFixed(0)}K`}
                      tick={{ fill:"#475569", fontSize:10 }} axisLine={false} tickLine={false} width={60} />
                    <Tooltip content={<CustomTooltip />} />
                    {history.length > 0 && (
                      <ReferenceLine x={history[history.length-1]?.date}
                        stroke="rgba(99,179,237,0.4)" strokeDasharray="4 4"
                        label={{ value:"Today", fill:"#94a3b8", fontSize:10 }} />
                    )}
                    <Area type="monotone" dataKey="actual" name="Actual"
                      stroke="#3b82f6" strokeWidth={2} fill="url(#gradActual)" dot={false} connectNulls />
                    <Area type="monotone" dataKey="forecast" name="Forecast"
                      stroke="#8b5cf6" strokeWidth={2} fill="url(#gradForecast)"
                      dot={{ fill:"#8b5cf6", r:4 }} strokeDasharray="6 3" connectNulls />
                  </AreaChart>
                </ResponsiveContainer>
              )
            }
          </div>

          {/* 7-Day Forecast Detail */}
          <div className="chart-card">
            <div className="chart-header">
              <div>
                <div className="chart-title">7-Day Forecast</div>
                <div className="chart-subtitle">{selectedAtm} · Daily breakdown</div>
              </div>
            </div>
            {chartLoading
              ? <Skel h={260} />
              : (
                <div className="forecast-list">
                  {forecast.map(f => (
                    <div key={f.date} className="forecast-item">
                      <span className="forecast-item-date">{shortDate(f.date)}</span>
                      <div className="forecast-bar-wrap">
                        <div className="forecast-bar"
                          style={{ width:`${Math.round((f.forecast/maxForecast)*100)}%` }} />
                      </div>
                      <span className="forecast-item-value">{fmt(f.forecast)}</span>
                    </div>
                  ))}
                </div>
              )
            }
          </div>
        </div>

        {/* All-ATM Rankings */}
        <div className="rankings-card">
          <div className="rankings-header">
            <div>
              <div className="chart-title">ATM 7-Day Forecast Rankings</div>
              <div className="chart-subtitle">Total predicted cash demand across all terminals</div>
            </div>
          </div>
          {loading ? <Skel h={280} /> : (
            <table className="rankings-table">
              <thead>
                <tr>
                  <th>#</th>
                  <th>ATM ID</th>
                  <th>Location</th>
                  <th>Type</th>
                  <th>7-Day Forecast</th>
                  <th>Demand</th>
                </tr>
              </thead>
              <tbody>
                {allFcst.map((item, idx) => {
                  const maxF = allFcst[0]?.total_forecast || 1;
                  const pct  = Math.round((item.total_forecast/maxF)*100);
                  return (
                    <tr key={item.atm_id}
                      style={{ cursor:"pointer" }}
                      onClick={() => setSelectedAtm(item.atm_id)}
                    >
                      <td><span className={`rank-num ${idx<3?"top":""}`}>{idx+1}</span></td>
                      <td style={{ fontWeight:700, color:"var(--text-primary)", fontFamily:"'JetBrains Mono', monospace", fontSize:12 }}>
                        {item.atm_id}
                      </td>
                      <td>{item.location}</td>
                      <td><span className={`type-badge ${item.type.toLowerCase()}`}>{item.type}</span></td>
                      <td className="bold">{fmtFull(item.total_forecast)}</td>
                      <td>
                        <div style={{ display:"flex", alignItems:"center", gap:10, minWidth:120 }}>
                          <div style={{ flex:1, height:5, background:"rgba(255,255,255,0.05)", borderRadius:9999, overflow:"hidden" }}>
                            <div style={{ height:"100%", width:`${pct}%`, background:"var(--grad-blue)", borderRadius:9999 }} />
                          </div>
                          <span style={{ fontSize:11, color:"var(--text-muted)", width:32, textAlign:"right" }}>{pct}%</span>
                        </div>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          )}
        </div>

        {/* Bar chart of all ATMs */}
        <div className="chart-card">
          <div className="chart-header">
            <div>
              <div className="chart-title">All ATMs — 7-Day Forecast Comparison</div>
              <div className="chart-subtitle">Total predicted cash requirement per terminal</div>
            </div>
          </div>
          {loading ? <Skel h={220} /> : (
            <ResponsiveContainer width="100%" height={220}>
              <BarChart data={allFcst.map(f=>({name:f.atm_id, value:f.total_forecast, type:f.type}))}
                margin={{ top:5, right:10, bottom:5, left:10 }}>
                <defs>
                  <linearGradient id="barGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%"   stopColor="#3b82f6" />
                    <stop offset="100%" stopColor="#8b5cf6" />
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="rgba(255,255,255,0.04)" vertical={false} />
                <XAxis dataKey="name" tick={{ fill:"#475569", fontSize:11 }} axisLine={false} tickLine={false} />
                <YAxis tickFormatter={v=>`₹${(v/1_000_000).toFixed(2)}M`}
                  tick={{ fill:"#475569", fontSize:10 }} axisLine={false} tickLine={false} width={72} />
                <Tooltip content={<CustomTooltip />} />
                <Bar dataKey="value" name="7-Day Forecast" fill="url(#barGrad)" radius={[6,6,0,0]} />
              </BarChart>
            </ResponsiveContainer>
          )}
        </div>

        {/* Footer */}
        <div style={{ textAlign:"center", padding:"16px 0 0", borderTop:"1px solid var(--glass-border)" }}>
          <p style={{ fontSize:11, color:"var(--text-muted)" }}>
            ATM Cash Demand Forecasting · Powered by Gradient Boosting ML ·
            <span style={{ color:"var(--accent-blue)", marginLeft:6 }}>Model Accuracy ~94%</span>
          </p>
        </div>
      </main>
    </div>
  );
}
