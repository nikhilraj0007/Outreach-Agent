'use client';

import { useState, useEffect } from 'react';

/* ── Reusable Sub-Components ───────────────────────────── */
function StatCard({ label, value, change, positive = true }: { label: string; value: string | number; change: string; positive?: boolean }) {
  return (
    <div className="stat-card">
      <div className="stat-label">{label}</div>
      <div className="stat-value">{value}</div>
      <div className={`stat-change ${positive ? 'up' : 'down'}`}>
        <svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="3" strokeLinecap="round" strokeLinejoin="round">
          {positive ? <polyline points="23 6 13.5 15.5 8.5 10.5 1 18"/> : <polyline points="23 18 13.5 8.5 8.5 13.5 1 6"/>}
        </svg>
        {change}
      </div>
    </div>
  );
}

function ActionCard({ label, value, color, icon }: { label: string; value: number; color: string; icon: React.ReactNode }) {
  const colorMap: Record<string, { bg: string; text: string; border: string }> = {
    red:    { bg: 'rgba(239, 68, 68, 0.08)',  text: '#ef4444', border: 'rgba(239, 68, 68, 0.15)' },
    blue:   { bg: 'rgba(128, 131, 255, 0.08)', text: '#c0c1ff', border: 'rgba(128, 131, 255, 0.15)' },
    orange: { bg: 'rgba(255, 185, 95, 0.08)',  text: '#ffb95f', border: 'rgba(255, 185, 95, 0.15)' },
  };
  const c = colorMap[color] || colorMap.blue;

  return (
    <div className="card" style={{ background: c.bg, borderColor: c.border, cursor: 'pointer' }}>
      <div className="flex-between">
        <div>
          <div style={{ fontSize: 28, fontWeight: 800, color: c.text, letterSpacing: '-0.04em' }}>{value}</div>
          <div style={{ fontSize: 13, fontWeight: 600, color: c.text, opacity: 0.8, marginTop: 4 }}>{label}</div>
        </div>
        <div style={{ opacity: 0.3, color: c.text }}>{icon}</div>
      </div>
    </div>
  );
}

/* ── Funnel Bar Component ─────────────────────────────── */
function FunnelChart() {
  const stages = [
    { label: 'Leads',     value: 312, color: '#8083ff' },
    { label: 'Sequenced', value: 145, color: '#c0c1ff' },
    { label: 'Replied',   value: 34,  color: '#4ae176' },
    { label: 'Booked',    value: 12,  color: '#ffb95f' },
    { label: 'Signed',    value: 4,   color: '#ff6b6b' },
  ];
  const maxVal = Math.max(...stages.map(s => s.value));

  return (
    <div style={{ display: 'flex', alignItems: 'flex-end', gap: 16, height: 180, paddingBottom: 28 }}>
      {stages.map((s) => (
        <div key={s.label} style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', height: '100%', justifyContent: 'flex-end' }}>
          <span style={{ fontSize: 14, fontWeight: 800, color: 'white', marginBottom: 6, textShadow: '0 1px 4px rgba(0,0,0,0.3)' }}>{s.value}</span>
          <div style={{
            width: '100%',
            height: `${Math.max((s.value / maxVal) * 100, 12)}%`,
            background: `linear-gradient(180deg, ${s.color} 0%, ${s.color}55 100%)`,
            borderRadius: '10px 10px 4px 4px',
            transition: 'all 0.3s ease',
            minHeight: 24
          }} />
          <span style={{ fontSize: 10, fontWeight: 600, color: '#908fa0', marginTop: 8, textAlign: 'center', whiteSpace: 'nowrap' }}>{s.label}</span>
        </div>
      ))}
    </div>
  );
}

/* ── Send Volume Chart (CSS Area Chart) ───────────────── */
function SendVolumeChart() {
  const data = [5, 8, 12, 15, 10, 18, 22, 25];
  const labels = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun', 'Mon'];
  const maxVal = Math.max(...data);

  return (
    <div>
      <div style={{ display: 'flex', alignItems: 'flex-end', gap: 8, height: 140 }}>
        {data.map((val, i) => (
          <div key={i} style={{ flex: 1, display: 'flex', flexDirection: 'column', alignItems: 'center', height: '100%', justifyContent: 'flex-end' }}>
            <span style={{ fontSize: 10, fontWeight: 700, color: '#c0c1ff', marginBottom: 4 }}>{val}</span>
            <div style={{
              width: '100%',
              height: `${(val / maxVal) * 100}%`,
              background: 'linear-gradient(180deg, #8083ff 0%, rgba(128, 131, 255, 0.15) 100%)',
              borderRadius: '6px 6px 2px 2px',
              minHeight: 8,
              transition: 'all 0.3s ease'
            }} />
          </div>
        ))}
      </div>
      <div style={{ display: 'flex', gap: 8, marginTop: 8 }}>
        {labels.map((l, i) => (
          <div key={i} style={{ flex: 1, textAlign: 'center', fontSize: 10, color: '#908fa0', fontWeight: 500 }}>{l}</div>
        ))}
      </div>
    </div>
  );
}

/* ── Source Bar Chart ─────────────────────────────────── */
function SourceChart() {
  const sources = [
    { label: 'EDGAR',  value: 18, color: '#8083ff' },
    { label: 'HN',     value: 12, color: '#4ae176' },
    { label: 'Reddit', value: 8,  color: '#ffb95f' },
    { label: 'Apollo', value: 4,  color: '#ff6b6b' },
  ];
  const maxVal = Math.max(...sources.map(s => s.value));

  return (
    <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
      {sources.map((s) => (
        <div key={s.label} style={{ display: 'flex', alignItems: 'center', gap: 12 }}>
          <span style={{ fontSize: 11, fontWeight: 700, color: '#908fa0', minWidth: 50, textAlign: 'right', letterSpacing: '0.05em', textTransform: 'uppercase' as const }}>{s.label}</span>
          <div style={{ flex: 1, height: 28, background: 'rgba(13, 14, 21, 0.5)', borderRadius: 6, overflow: 'hidden' }}>
            <div style={{
              height: '100%',
              width: `${(s.value / maxVal) * 100}%`,
              background: `linear-gradient(90deg, ${s.color} 0%, ${s.color}88 100%)`,
              borderRadius: 6,
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'flex-end',
              paddingRight: 10,
              transition: 'width 0.6s ease',
              minWidth: 36
            }}>
              <span style={{ fontSize: 11, fontWeight: 800, color: 'white', textShadow: '0 1px 2px rgba(0,0,0,0.3)' }}>{s.value}</span>
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}

/* ── Main Dashboard Page ─────────────────────────────── */
export default function DashboardPage() {
  const [mounted, setMounted] = useState(false);
  useEffect(() => setMounted(true), []);

  if (!mounted) return null;

  return (
    <div className="main-content" style={{ opacity: mounted ? 1 : 0, transition: 'opacity 0.4s ease' }}>
      {/* Header */}
      <div className="page-header">
        <h1>
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <rect x="3" y="3" width="7" height="7" rx="1"/>
            <rect x="14" y="3" width="7" height="7" rx="1"/>
            <rect x="3" y="14" width="7" height="7" rx="1"/>
            <rect x="14" y="14" width="7" height="7" rx="1"/>
          </svg>
          Dashboard
        </h1>
        <p>Weekly pipeline overview</p>
      </div>

      {/* KPI Stats Row */}
      <div className="stats-grid">
        <StatCard label="New Leads"    value={42} change="+14 this week" positive />
        <StatCard label="Emails Sent"  value={28} change="+7 this week"  positive />
        <StatCard label="Replies"      value={8}  change="+2 this week"  positive />
        <StatCard label="Demos Booked" value={3}  change="+1 this week"  positive />
      </div>

      {/* Action Cards Row */}
      <div className="grid-3" style={{ marginBottom: 24 }}>
        <ActionCard label="Replies Awaiting" value={3} color="red" icon={
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5"><path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/><polyline points="22,6 12,13 2,6"/></svg>
        } />
        <ActionCard label="LinkedIn Queue" value={14} color="blue" icon={
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="8" y1="12" x2="16" y2="12"/><line x1="8" y1="8" x2="16" y2="8"/><line x1="8" y1="16" x2="12" y2="16"/></svg>
        } />
        <ActionCard label="Reddit Signals" value={5} color="orange" icon={
          <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5"><circle cx="12" cy="12" r="10"/><path d="M8 14s1.5 2 4 2 4-2 4-2"/><line x1="9" y1="9" x2="9.01" y2="9"/><line x1="15" y1="9" x2="15.01" y2="9"/></svg>
        } />
      </div>

      {/* Charts Row */}
      <div className="grid-2" style={{ marginBottom: 24 }}>
        <div className="card">
          <div className="card-header">
            <div>
              <div className="card-title">Pipeline Funnel</div>
              <div className="card-subtitle">Lead → Signed conversion</div>
            </div>
          </div>
          <FunnelChart />
        </div>
        <div className="card">
          <div className="card-header">
            <div>
              <div className="card-title">Daily Send Volume</div>
              <div className="card-subtitle">8-day outreach trend</div>
            </div>
          </div>
          <SendVolumeChart />
        </div>
      </div>

      {/* Lead Sources */}
      <div className="card">
        <div className="card-header">
          <div>
            <div className="card-title">Lead Performance by Source</div>
            <div className="card-subtitle">Top 4 converting channels</div>
          </div>
        </div>
        <SourceChart />
      </div>
    </div>
  );
}
