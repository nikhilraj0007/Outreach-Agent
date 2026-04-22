'use client';

import { useState } from 'react';

const replies = [
  {
    id: 1,
    ceo: 'Guillermo Rauch',
    company: 'Vercel',
    classification: 'interested',
    confidence: 95,
    original: 'Yeah this looks interesting. Can we do a quick call this week? Thursday afternoon works for me.',
    proposed: "Hi Guillermo,\n\nGreat to hear! I'd love to walk you through the dashboard live.\n\nHere's my calendar for this week — pick whatever slot works:\nhttps://cal.com/nikhil/15min\n\nLooking forward to it.\n\nNikhil",
    timeAgo: '30m ago',
    slaStatus: 'ok',
  },
  {
    id: 2,
    ceo: 'James Hawkins',
    company: 'PostHog',
    classification: 'not_interested',
    confidence: 90,
    original: 'Thanks but we recently hired a CFO so this isn\'t really something we need right now. Best of luck though!',
    proposed: null,
    timeAgo: '90m ago',
    slaStatus: 'ok',
  },
  {
    id: 3,
    ceo: 'Karri Saarinen',
    company: 'Linear',
    classification: 'question',
    confidence: 85,
    original: 'Can you send more info about pricing? Also curious how this compares to what we\'re doing internally with Metabase.',
    proposed: "Hi Karri,\n\nGreat question! Our retainer is $1,500-3,000/month depending on data complexity. Unlike Metabase, which is a BI tool, we build a full revenue intelligence layer — automated leakage detection, cohort analysis, and AI-powered anomaly alerts.\n\nHere's a 3-min walkthrough: [Loom link]\n\nWant to hop on a quick 15-min call to dive deeper?\nhttps://cal.com/nikhil/15min\n\nNikhil",
    timeAgo: '1h 55m ago',
    slaStatus: 'warning',
  },
];

function ClassificationBadge({ type, confidence }: { type: string; confidence: number }) {
  return (
    <span className={`reply-classification ${type}`}>
      {type.replace('_', ' ')} · {confidence}%
    </span>
  );
}

export default function RepliesPage() {
  const [dismissed, setDismissed] = useState<number[]>([]);

  const visible = replies.filter(r => !dismissed.includes(r.id));

  return (
    <div className="main-content">
      <div className="page-header">
        <h1>
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M4 4h16c1.1 0 2 .9 2 2v12c0 1.1-.9 2-2 2H4c-1.1 0-2-.9-2-2V6c0-1.1.9-2 2-2z"/>
            <polyline points="22,6 12,13 2,6"/>
          </svg>
          Reply Center
        </h1>
        <p>
          {visible.length} replies awaiting review •{' '}
          <span className="pulse" style={{ color: '#ef4444', fontWeight: 700 }}>⚡ 2-hour SLA</span>
        </p>
      </div>

      <div style={{ fontSize: 11, fontWeight: 700, letterSpacing: '0.08em', textTransform: 'uppercase' as const, color: '#908fa0', marginBottom: 16 }}>
        PENDING REVIEW ({visible.length})
      </div>

      {visible.map((reply) => (
        <div key={reply.id} className="reply-card" style={reply.slaStatus === 'warning' ? { borderColor: 'rgba(255, 185, 95, 0.25)' } : {}}>
          <div className="reply-meta">
            <span style={{ fontWeight: 700, color: '#e3e1ec', fontSize: 15 }}>{reply.ceo}</span>
            <span style={{ color: '#908fa0', fontSize: 12 }}>at</span>
            <span style={{ fontWeight: 600, color: '#c7c4d7', fontSize: 13 }}>{reply.company}</span>
            <ClassificationBadge type={reply.classification} confidence={reply.confidence} />
            <span style={{ marginLeft: 'auto', fontSize: 12, color: reply.slaStatus === 'warning' ? '#ffb95f' : '#908fa0', fontWeight: reply.slaStatus === 'warning' ? 700 : 400 }}>
              {reply.slaStatus === 'warning' && '⚠ '}
              {reply.timeAgo}
            </span>
          </div>

          <div className="reply-original">
            &ldquo;{reply.original}&rdquo;
          </div>

          {reply.proposed && (
            <>
              <div style={{ fontSize: 10, fontWeight: 700, letterSpacing: '0.08em', textTransform: 'uppercase' as const, color: '#908fa0', marginBottom: 6 }}>
                PROPOSED REPLY
              </div>
              <div className="reply-proposed" style={{ whiteSpace: 'pre-wrap' }}>
                {reply.proposed}
              </div>
            </>
          )}

          <div className="queue-card-actions">
            {reply.proposed && (
              <button className="btn btn-success btn-sm">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2.5"><polyline points="20 6 9 17 4 12"/></svg>
                Approve &amp; Send
              </button>
            )}
            {reply.proposed && (
              <button className="btn btn-secondary btn-sm">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
                Edit Reply
              </button>
            )}
            <button className="btn btn-danger btn-sm" onClick={() => setDismissed([...dismissed, reply.id])}>
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
              Dismiss
            </button>
          </div>
        </div>
      ))}

      {visible.length === 0 && (
        <div className="empty-state">
          <svg width="64" height="64" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5"><polyline points="20 6 9 17 4 12"/></svg>
          <h3>All caught up!</h3>
          <p>No replies awaiting review. Check back later.</p>
        </div>
      )}
    </div>
  );
}
