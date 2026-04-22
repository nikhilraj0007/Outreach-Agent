'use client';

import { useState } from 'react';

const statuses = ['All', 'New', 'Enriched', 'Scored', 'Sequenced', 'Replied', 'Booked', 'Signed', 'Nurture', 'Archived'];

const leads = [
  { company: 'Vercel',      domain: 'vercel.com',      ceo: 'Guillermo Rauch',   email: 'guillermo@vercel.com',  icp: 92, status: 'sequenced', source: 'edgar',  funding: 'Series D',  hasCfo: false },
  { company: 'Linear',      domain: 'linear.app',      ceo: 'Karri Saarinen',    email: 'karri@linear.app',      icp: 88, status: 'replied',   source: 'hn',     funding: 'Series B',  hasCfo: false },
  { company: 'Raycast',     domain: 'raycast.com',      ceo: 'Thomas Mann',       email: 'thomas@raycast.com',    icp: 85, status: 'scored',    source: 'edgar',  funding: 'Series B',  hasCfo: false },
  { company: 'PostHog',     domain: 'posthog.com',      ceo: 'James Hawkins',     email: 'james@posthog.com',     icp: 78, status: 'booked',    source: 'hn',     funding: 'Series B',  hasCfo: true  },
  { company: 'Cal.com',     domain: 'cal.com',          ceo: 'Peer Richelsen',    email: 'peer@cal.com',          icp: 72, status: 'enriched',  source: 'reddit', funding: 'Series A',  hasCfo: false },
  { company: 'Resend',      domain: 'resend.com',       ceo: 'Zeno Rocha',        email: 'zeno@resend.com',       icp: 90, status: 'new',       source: 'edgar',  funding: 'Seed',      hasCfo: false },
  { company: 'Supabase',    domain: 'supabase.com',     ceo: 'Paul Copplestone',  email: 'paul@supabase.com',     icp: 95, status: 'signed',    source: 'hn',     funding: 'Series C',  hasCfo: true  },
  { company: 'Railway',     domain: 'railway.app',      ceo: 'Jake Cooper',       email: 'jake@railway.app',      icp: 60, status: 'sequenced', source: 'reddit', funding: 'Series A',  hasCfo: false },
  { company: 'Dub.co',      domain: 'dub.co',           ceo: 'Steven Tey',        email: 'steven@dub.co',         icp: 55, status: 'new',       source: 'hn',     funding: 'Seed',      hasCfo: false },
  { company: 'Tinybird',    domain: 'tinybird.co',      ceo: 'Jorge Gómez',       email: 'jorge@tinybird.co',     icp: 82, status: 'enriched',  source: 'apollo', funding: 'Series B',  hasCfo: false },
  { company: 'Neon',        domain: 'neon.tech',        ceo: 'Nikita Shamgunov',  email: 'nikita@neon.tech',      icp: 45, status: 'nurture',   source: 'edgar',  funding: 'Series B',  hasCfo: true  },
  { company: 'Trigger.dev', domain: 'trigger.dev',      ceo: 'Matt Aitken',       email: 'matt@trigger.dev',      icp: 68, status: 'scored',    source: 'hn',     funding: 'Seed',      hasCfo: false },
];

function IcpBadge({ score }: { score: number }) {
  const cls = score >= 80 ? 'icp-high' : score >= 50 ? 'icp-medium' : 'icp-low';
  return <span className={`icp-score ${cls}`}>{score}</span>;
}

function StatusBadge({ status }: { status: string }) {
  return <span className={`badge badge-${status}`}>{status.replace('_', ' ')}</span>;
}

function SourceBadge({ source }: { source: string }) {
  const colors: Record<string, string> = {
    edgar:  '#8083ff',
    hn:     '#4ae176',
    reddit: '#ffb95f',
    apollo: '#ff6b6b',
  };
  return (
    <span style={{
      fontSize: 10,
      fontWeight: 700,
      padding: '2px 8px',
      borderRadius: 999,
      background: `${colors[source]}18`,
      color: colors[source],
      textTransform: 'uppercase',
      letterSpacing: '0.05em'
    }}>
      {source}
    </span>
  );
}

export default function LeadsPage() {
  const [activeFilter, setActiveFilter] = useState('All');
  const [search, setSearch] = useState('');

  const filtered = leads.filter(l => {
    if (activeFilter !== 'All' && l.status !== activeFilter.toLowerCase()) return false;
    if (search && !l.company.toLowerCase().includes(search.toLowerCase()) && !l.ceo.toLowerCase().includes(search.toLowerCase())) return false;
    return true;
  });

  return (
    <div className="main-content">
      <div className="page-header">
        <div className="flex-between">
          <div>
            <h1>
              <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
                <path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/>
                <circle cx="9" cy="7" r="4"/>
                <path d="M22 21v-2a4 4 0 0 0-3-3.87"/>
                <path d="M16 3.13a4 4 0 0 1 0 7.75"/>
              </svg>
              Leads
            </h1>
            <p>{filtered.length} leads in pipeline</p>
          </div>
          <a href="/import" className="btn btn-primary">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="17 8 12 3 7 8"/><line x1="12" y1="3" x2="12" y2="15"/><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/></svg>
            Import Leads
          </a>
        </div>
      </div>

      {/* Search + Filter Bar */}
      <div className="filters-bar">
        <div style={{ position: 'relative', maxWidth: 340 }}>
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#908fa0" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round" style={{ position: 'absolute', left: 12, top: '50%', transform: 'translateY(-50%)' }}>
            <circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/>
          </svg>
          <input
            type="text"
            className="input"
            placeholder="Search leads by name or company..."
            value={search}
            onChange={e => setSearch(e.target.value)}
            style={{ paddingLeft: 36 }}
          />
        </div>
        <div className="flex-center" style={{ gap: 6, flexWrap: 'wrap' }}>
          {statuses.map(s => (
            <button
              key={s}
              className={`filter-chip ${activeFilter === s ? 'active' : ''}`}
              onClick={() => setActiveFilter(s)}
            >
              {s}
            </button>
          ))}
        </div>
      </div>

      {/* Table */}
      <div className="table-container">
        <table>
          <thead>
            <tr>
              <th>Company</th>
              <th>CEO / Founder</th>
              <th>ICP</th>
              <th>Status</th>
              <th>Source</th>
              <th>Funding</th>
              <th>CFO</th>
              <th>Actions</th>
            </tr>
          </thead>
          <tbody>
            {filtered.map((lead) => (
              <tr key={lead.company}>
                <td>
                  <div style={{ fontWeight: 600, color: '#e3e1ec' }}>{lead.company}</div>
                  <div style={{ fontSize: 11, color: '#908fa0' }}>{lead.domain}</div>
                </td>
                <td>
                  <div style={{ fontWeight: 500, color: '#c7c4d7' }}>{lead.ceo}</div>
                  <div style={{ fontSize: 11, color: '#908fa0' }}>{lead.email}</div>
                </td>
                <td><IcpBadge score={lead.icp} /></td>
                <td><StatusBadge status={lead.status} /></td>
                <td><SourceBadge source={lead.source} /></td>
                <td style={{ fontSize: 12, color: '#c7c4d7' }}>{lead.funding}</td>
                <td>
                  {lead.hasCfo ? (
                    <span style={{ color: '#ef4444', fontSize: 12, fontWeight: 700 }}>Yes ✕</span>
                  ) : (
                    <span style={{ color: '#4ae176', fontSize: 12, fontWeight: 700 }}>No ✓</span>
                  )}
                </td>
                <td>
                  <div className="flex-center" style={{ gap: 4 }}>
                    <button className="btn btn-ghost btn-xs" title="View">
                      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
                    </button>
                    <button className="btn btn-ghost btn-xs" title="Re-enrich">
                      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/></svg>
                    </button>
                    <button className="btn btn-ghost btn-xs" title="Archive">
                      <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>

      {/* Pagination */}
      <div className="flex-between" style={{ marginTop: 16 }}>
        <span style={{ fontSize: 12, color: '#908fa0' }}>Showing {filtered.length} of {leads.length} leads</span>
        <div className="flex-center" style={{ gap: 4 }}>
          <button className="btn btn-ghost btn-sm" disabled>← Prev</button>
          <button className="btn btn-sm" style={{ background: 'rgba(128, 131, 255, 0.12)', color: '#c0c1ff', border: 'none' }}>1</button>
          <button className="btn btn-ghost btn-sm">2</button>
          <button className="btn btn-ghost btn-sm">3</button>
          <button className="btn btn-ghost btn-sm">Next →</button>
        </div>
      </div>
    </div>
  );
}
