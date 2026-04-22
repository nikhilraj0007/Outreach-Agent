'use client';

import { useState } from 'react';

const queueItems = [
  {
    id: 1,
    ceo: 'Guillermo Rauch',
    company: 'Vercel',
    icp: 92,
    stage: 'connect',
    stageLabel: 'Connection Request',
    stageColor: '#8083ff',
    message: `Hi Guillermo,

Been following Vercel's journey since the $150M Series D — the way you've made frontend deployment feel like magic is remarkable.

I build revenue intelligence systems for funded SaaS companies. Recently helped a similar-stage company discover $7.8K/month in failed payment retries they had no idea about.

Would love to connect and share a quick insight about Vercel-scale revenue ops.

Nikhil`,
  },
  {
    id: 2,
    ceo: 'Karri Saarinen',
    company: 'Linear',
    icp: 88,
    stage: 'followup_0',
    stageLabel: 'Day-0 Follow Up',
    stageColor: '#ffb95f',
    message: `Hi Karri,

Thanks for connecting! Quick follow-up on what I mentioned about revenue intelligence.

For Series B SaaS at Linear's scale, we typically find $3K-10K/month in hidden revenue leakage — failed payment retries, expired cards, pricing gaps.

Built a 3-min walkthrough: [Loom link]

Worth a 15-min call this week?

Nikhil`,
  },
  {
    id: 3,
    ceo: 'James Hawkins',
    company: 'PostHog',
    icp: 78,
    stage: 'followup_3',
    stageLabel: 'Day-3 Follow Up',
    stageColor: '#ffb95f',
    message: `Hi James,

Following up from our last exchange. Quick benchmark for PostHog:

At your open-source + cloud hybrid model, there's usually a gap between self-hosted conversion and cloud revenue attribution. Last client in a similar setup recovered $12K/month by fixing this.

Happy to share specifics in a quick 15-min call.

Nikhil`,
  },
  {
    id: 4,
    ceo: 'Steven Tey',
    company: 'Dub.co',
    icp: 55,
    stage: 'breakup',
    stageLabel: 'Day-8 Breakup',
    stageColor: '#ef4444',
    message: `Hi Steven,

Last message from me — totally understand if the timing's off for Dub.co right now.

If revenue intelligence is ever on the roadmap:
1. Reply "later" and I'll reach back in Q3
2. Reply "scan" and I'll run a free leakage scan
3. No response and I'll assume not a fit

Best of luck scaling Dub!

Nikhil`,
  },
  {
    id: 5,
    ceo: 'Zeno Rocha',
    company: 'Resend',
    icp: 90,
    stage: 'connect',
    stageLabel: 'Connection Request',
    stageColor: '#8083ff',
    message: `Hi Zeno,

Congrats on the Resend seed raise — building the modern email API is a massive opportunity. The developer-first approach reminds me of what Stripe did for payments.

I help funded SaaS startups build revenue intelligence dashboards. Found $4.2K/month in hidden leakage for a company at a similar stage.

Would love to connect!

Nikhil`,
  },
];

function StageBadge({ label, color }: { label: string; color: string }) {
  return (
    <span style={{
      fontSize: 10,
      fontWeight: 700,
      padding: '3px 10px',
      borderRadius: 999,
      background: `${color}18`,
      color,
      letterSpacing: '0.03em',
    }}>
      {label}
    </span>
  );
}

export default function LinkedInQueuePage() {
  const [activeTab, setActiveTab] = useState('queued');
  const [copiedId, setCopiedId] = useState<number | null>(null);

  const handleCopy = (id: number, text: string) => {
    navigator.clipboard.writeText(text);
    setCopiedId(id);
    setTimeout(() => setCopiedId(null), 2000);
  };

  return (
    <div className="main-content">
      <div className="page-header">
        <h1>
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <rect x="3" y="3" width="18" height="18" rx="2"/>
            <line x1="8" y1="12" x2="16" y2="12"/>
            <line x1="8" y1="8" x2="16" y2="8"/>
            <line x1="8" y1="16" x2="12" y2="16"/>
          </svg>
          LinkedIn Queue
        </h1>
        <p>Tonight&apos;s outreach — {queueItems.length} cards ready</p>
      </div>

      {/* Tabs */}
      <div className="tabs">
        <button className={`tab ${activeTab === 'queued' ? 'active' : ''}`} onClick={() => setActiveTab('queued')}>
          Queued ({queueItems.length})
        </button>
        <button className={`tab ${activeTab === 'sent' ? 'active' : ''}`} onClick={() => setActiveTab('sent')}>
          Sent
        </button>
        <button className={`tab ${activeTab === 'accepted' ? 'active' : ''}`} onClick={() => setActiveTab('accepted')}>
          Accepted
        </button>
      </div>

      {activeTab === 'queued' && queueItems.map((item) => (
        <div key={item.id} className="queue-card">
          <div className="queue-card-header">
            <div>
              <div className="queue-card-name">{item.ceo}</div>
              <div className="queue-card-company">
                {item.company}
                <span className={`icp-score ${item.icp >= 80 ? 'icp-high' : item.icp >= 50 ? 'icp-medium' : 'icp-low'}`}>{item.icp}</span>
                <StageBadge label={item.stageLabel} color={item.stageColor} />
              </div>
            </div>
          </div>

          <div className="queue-card-body">{item.message}</div>

          <div className="queue-card-actions">
            <button className="btn btn-primary btn-sm">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M16 8a6 6 0 0 1 6 6v7h-4v-7a2 2 0 0 0-2-2 2 2 0 0 0-2 2v7h-4v-7a6 6 0 0 1 6-6z"/><rect x="2" y="9" width="4" height="12"/><circle cx="4" cy="4" r="2"/></svg>
              Open LinkedIn
            </button>
            <button
              className="btn btn-secondary btn-sm"
              onClick={() => handleCopy(item.id, item.message)}
            >
              {copiedId === item.id ? (
                <><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="#4ae176" strokeWidth="2.5"><polyline points="20 6 9 17 4 12"/></svg> Copied!</>
              ) : (
                <><svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><rect x="9" y="9" width="13" height="13" rx="2" ry="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/></svg> Copy</>
              )}
            </button>
            <button className="btn btn-success btn-sm">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="20 6 9 17 4 12"/></svg>
              Mark Sent
            </button>
            <button className="btn btn-ghost btn-sm">Skip</button>
            <button className="btn btn-ghost btn-sm">
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><polyline points="23 4 23 10 17 10"/><path d="M20.49 15a9 9 0 1 1-2.12-9.36L23 10"/></svg>
              Regenerate
            </button>
          </div>
        </div>
      ))}

      {activeTab !== 'queued' && (
        <div className="empty-state">
          <svg width="48" height="48" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5"><rect x="3" y="3" width="18" height="18" rx="2"/><line x1="8" y1="12" x2="16" y2="12"/></svg>
          <h3>No {activeTab} items yet</h3>
          <p>Items will appear here after you process them from the queue.</p>
        </div>
      )}
    </div>
  );
}
