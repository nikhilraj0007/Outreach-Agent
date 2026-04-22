'use client';

import { useState } from 'react';

const rampSchedule = [
  { phase: 'Warm-up',  days: '1–3',  cap: 5,  status: 'current' },
  { phase: 'Ramp 1',   days: '4–7',  cap: 10, status: 'pending' },
  { phase: 'Ramp 2',   days: '8–14', cap: 15, status: 'pending' },
  { phase: 'Ramp 3',   days: '15–21',cap: 20, status: 'pending' },
  { phase: 'Cruise',   days: '22+',  cap: 25, status: 'pending' },
];

export default function CampaignsPage() {
  const [killSwitch, setKillSwitch] = useState(false);
  const [loomUrl, setLoomUrl] = useState('');
  const [icpThreshold, setIcpThreshold] = useState(65);

  return (
    <div className="main-content">
      <div className="page-header">
        <h1>
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M22 12h-4l-3 9L9 3l-3 9H2"/>
          </svg>
          Campaign Control
        </h1>
        <p>Email sequence configuration &amp; kill switch management</p>
      </div>

      {/* Kill Switch Panel */}
      <div className="card" style={{
        borderColor: killSwitch ? 'rgba(74, 225, 118, 0.25)' : 'rgba(239, 68, 68, 0.25)',
        boxShadow: killSwitch ? '0 0 30px rgba(74, 225, 118, 0.05)' : '0 0 30px rgba(239, 68, 68, 0.05)',
        marginBottom: 24
      }}>
        <div className="flex-between" style={{ marginBottom: 20 }}>
          <div className="flex-center" style={{ gap: 10 }}>
            <div style={{
              width: 40,
              height: 40,
              borderRadius: 12,
              background: killSwitch ? 'rgba(74, 225, 118, 0.12)' : 'rgba(239, 68, 68, 0.12)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: killSwitch ? '#4ae176' : '#ef4444'
            }}>
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
            </div>
            <div>
              <div style={{ fontSize: 15, fontWeight: 700, color: '#e3e1ec' }}>Kill Switch</div>
              <div style={{ fontSize: 12, color: killSwitch ? '#4ae176' : '#ef4444', fontWeight: 600 }}>
                {killSwitch ? '🟢 ACTIVE — Emails are being sent' : '🔴 LOCKED — No emails will send'}
              </div>
            </div>
          </div>
        </div>

        <div className="grid-2">
          <div className="card-glass">
            <div className="form-label">Layer 1 — Email Sending</div>
            <div className="flex-between" style={{ marginTop: 8 }}>
              <span style={{ fontSize: 13, color: '#c7c4d7' }}>Enable outbound emails</span>
              <button
                className={`btn btn-sm ${killSwitch ? 'btn-success' : 'btn-danger'}`}
                onClick={() => setKillSwitch(!killSwitch)}
                style={{ minWidth: 90 }}
              >
                {killSwitch ? 'Enabled' : 'Disabled'}
              </button>
            </div>
          </div>
          <div className="card-glass">
            <div className="form-label">Layer 2 — Loom Demo URL</div>
            <input
              type="text"
              className="input"
              placeholder="https://www.loom.com/share/..."
              value={loomUrl}
              onChange={e => setLoomUrl(e.target.value)}
              style={{ marginTop: 8 }}
            />
          </div>
        </div>
      </div>

      {/* Email Sequence + Settings */}
      <div className="grid-2" style={{ marginBottom: 24 }}>
        <div className="card">
          <div className="card-title" style={{ marginBottom: 16 }}>Email Sequence</div>
          {[
            { step: 1, day: 'Day 1', label: 'Loom + problem anchor', color: '#8083ff', desc: 'Personalized outreach with funding context and Loom walkthrough.' },
            { step: 2, day: 'Day 4', label: 'Social proof', color: '#a78bfa', desc: 'Industry benchmark data and client success metrics.' },
            { step: 3, day: 'Day 10', label: 'CTA-only breakup', color: '#4ae176', desc: '3-option format: later, scan, or close out.' },
          ].map(s => (
            <div key={s.step} style={{
              display: 'flex',
              gap: 12,
              padding: '14px 0',
              borderBottom: s.step < 3 ? '1px solid rgba(70, 69, 84, 0.1)' : 'none'
            }}>
              <div style={{
                width: 32,
                height: 32,
                borderRadius: 8,
                background: `${s.color}18`,
                color: s.color,
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
                fontSize: 13,
                fontWeight: 800,
                flexShrink: 0
              }}>
                {s.step}
              </div>
              <div>
                <div className="flex-center" style={{ gap: 8 }}>
                  <span style={{ fontSize: 13, fontWeight: 700, color: '#e3e1ec' }}>{s.day}</span>
                  <span style={{ fontSize: 10, fontWeight: 700, padding: '2px 8px', borderRadius: 999, background: `${s.color}18`, color: s.color }}>{s.label}</span>
                </div>
                <div style={{ fontSize: 12, color: '#908fa0', marginTop: 4 }}>{s.desc}</div>
              </div>
            </div>
          ))}
        </div>

        <div className="card">
          <div className="card-title" style={{ marginBottom: 16 }}>Campaign Settings</div>

          <div style={{ marginBottom: 16 }}>
            <div className="form-label">Min ICP Score to Send</div>
            <div className="flex-between" style={{ marginTop: 4 }}>
              <input
                type="range"
                min={0}
                max={100}
                value={icpThreshold}
                onChange={e => setIcpThreshold(Number(e.target.value))}
                style={{ flex: 1, accentColor: '#8083ff' }}
              />
              <span style={{ fontSize: 16, fontWeight: 800, color: '#c0c1ff', marginLeft: 12, minWidth: 32, textAlign: 'right' }}>{icpThreshold}</span>
            </div>
          </div>

          <div style={{ marginBottom: 16 }}>
            <div className="form-label">Cal.com Booking URL</div>
            <input type="text" className="input" placeholder="https://cal.com/you/15min" />
          </div>

          <div className="grid-2" style={{ marginBottom: 16 }}>
            <div>
              <div className="form-label">Sender Name</div>
              <input type="text" className="input" defaultValue="Nikhil" />
            </div>
            <div>
              <div className="form-label">Sender Email</div>
              <input type="text" className="input" defaultValue="nikhil@yourdomain.com" />
            </div>
          </div>

          <div className="grid-2" style={{ marginBottom: 16 }}>
            <div>
              <div className="form-label">Send Window Start</div>
              <input type="time" className="input" defaultValue="09:00" />
            </div>
            <div>
              <div className="form-label">Send Window End</div>
              <input type="time" className="input" defaultValue="18:00" />
            </div>
          </div>

          <button className="btn btn-primary" style={{ width: '100%' }}>Save Settings</button>
        </div>
      </div>

      {/* Ramp Schedule */}
      <div className="card">
        <div className="card-header">
          <div className="card-title">Send Ramp Schedule</div>
          <span style={{ fontSize: 11, color: '#908fa0' }}>7-day warm-up to protect domain reputation</span>
        </div>
        <div className="table-container">
          <table>
            <thead>
              <tr>
                <th>Phase</th>
                <th>Days</th>
                <th>Daily Cap</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {rampSchedule.map(r => (
                <tr key={r.phase}>
                  <td style={{ fontWeight: 600, color: '#e3e1ec' }}>{r.phase}</td>
                  <td>{r.days}</td>
                  <td>
                    <span style={{ fontWeight: 800, color: '#c0c1ff' }}>{r.cap}</span>
                    <span style={{ color: '#908fa0' }}> / day</span>
                  </td>
                  <td>
                    <span className={`badge ${r.status === 'current' ? 'badge-replied' : 'badge-nurture'}`}>
                      {r.status === 'current' ? '● Current' : 'Pending'}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
