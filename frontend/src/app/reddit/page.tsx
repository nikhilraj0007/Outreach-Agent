'use client';

import { useState } from 'react';

const signals = [
  {
    id: 1,
    title: 'Looking for revenue tracking tools for B2B SaaS',
    snippet: 'We just hit $500k ARR and need better visibility into churn, expansion revenue, and payment failures. Currently using spreadsheets which is...',
    subreddit: 'r/SaaS',
    username: 'u/startupfounder92',
    signalType: 'tool_search',
    strength: 90,
    color: '#3b82f6',
    timeAgo: '2h ago',
  },
  {
    id: 2,
    title: 'Just closed our Series A - what ops tools should we invest in?',
    snippet: 'Raised $8M from Sequoia. Team of 15 now. Looking to professionalize our revenue operations before we scale the team further...',
    subreddit: 'r/startups',
    username: 'u/series_a_ceo',
    signalType: 'funding_announcement',
    strength: 85,
    color: '#22c55e',
    timeAgo: '4h ago',
  },
  {
    id: 3,
    title: 'Struggling with revenue forecasting as we scale past $1M ARR',
    snippet: 'Our models are completely wrong every quarter. Between usage-based pricing and annual contracts, we can\'t get a handle on predicted revenue...',
    subreddit: 'r/Entrepreneur',
    username: 'u/scale_problems',
    signalType: 'pain_point',
    strength: 95,
    color: '#ef4444',
    timeAgo: '6h ago',
  },
  {
    id: 4,
    title: 'Comparing Stripe Revenue Recognition vs building custom dashboards',
    snippet: 'Has anyone built their own revenue recognition system? Stripe\'s built-in is OK but lacks the cohort analysis we need for board reporting...',
    subreddit: 'r/SaaS',
    username: 'u/stripe_user_99',
    signalType: 'competitor_mention',
    strength: 70,
    color: '#ffb95f',
    timeAgo: '12h ago',
  },
];

const watchlist = [
  { username: 'startupfounder92', subreddit: 'r/SaaS', addedAt: '2 days ago', activity: 'Active' },
  { username: 'scale_problems', subreddit: 'r/Entrepreneur', addedAt: '5 days ago', activity: 'Active' },
  { username: 'series_a_ceo', subreddit: 'r/startups', addedAt: '1 week ago', activity: 'Quiet' },
];

function StrengthBar({ value, color }: { value: number; color: string }) {
  return (
    <div style={{ display: 'flex', alignItems: 'center', gap: 8 }}>
      <div style={{ width: 60, height: 4, background: 'rgba(13, 14, 21, 0.5)', borderRadius: 2, overflow: 'hidden' }}>
        <div style={{ width: `${value}%`, height: '100%', background: color, borderRadius: 2, transition: 'width 0.6s ease' }} />
      </div>
      <span style={{ fontSize: 11, fontWeight: 700, color }}>{value}%</span>
    </div>
  );
}

export default function RedditPage() {
  const [activeTab, setActiveTab] = useState('signals');

  return (
    <div className="main-content">
      <div className="page-header">
        <h1>
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="#ff6b35" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <circle cx="12" cy="12" r="10"/>
            <path d="M8 14s1.5 2 4 2 4-2 4-2"/>
            <circle cx="9" cy="9" r="0.5" fill="#ff6b35"/>
            <circle cx="15" cy="9" r="0.5" fill="#ff6b35"/>
          </svg>
          Reddit Intelligence
        </h1>
        <p>Buy-intent signals from 7 monitored subreddits</p>
      </div>

      <div className="tabs">
        <button className={`tab ${activeTab === 'signals' ? 'active' : ''}`} onClick={() => setActiveTab('signals')}>
          Signals ({signals.length})
        </button>
        <button className={`tab ${activeTab === 'watchlist' ? 'active' : ''}`} onClick={() => setActiveTab('watchlist')}>
          Watchlist ({watchlist.length})
        </button>
      </div>

      {activeTab === 'signals' && signals.map((signal) => (
        <div key={signal.id} className="signal-card" style={{ borderLeft: `3px solid ${signal.color}` }}>
          <div className="signal-icon" style={{ background: `${signal.color}18`, color: signal.color }}>
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>
            </svg>
          </div>
          <div className="signal-content">
            <div className="signal-title">{signal.title}</div>
            <div className="signal-snippet">{signal.snippet}</div>
            <div className="flex-between" style={{ marginTop: 10 }}>
              <div className="flex-center" style={{ gap: 8, flexWrap: 'wrap' }}>
                <span style={{ fontSize: 10, fontWeight: 700, padding: '2px 8px', borderRadius: 999, background: `${signal.color}18`, color: signal.color, letterSpacing: '0.03em', textTransform: 'uppercase' }}>
                  {signal.signalType.replace('_', ' ')}
                </span>
                <span style={{ fontSize: 11, color: '#908fa0' }}>{signal.subreddit}</span>
                <span style={{ fontSize: 11, color: '#908fa0' }}>• {signal.username}</span>
                <StrengthBar value={signal.strength} color={signal.color} />
                <span style={{ fontSize: 11, color: '#908fa0' }}>{signal.timeAgo}</span>
              </div>
              <div className="flex-center" style={{ gap: 4 }}>
                <button className="btn btn-secondary btn-xs">View</button>
                <button className="btn btn-ghost btn-xs" title="Add to Watchlist">
                  <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
                </button>
              </div>
            </div>
          </div>
        </div>
      ))}

      {activeTab === 'watchlist' && (
        <div className="card">
          <div className="card-header">
            <div className="card-title">Tracked Users</div>
            <button className="btn btn-primary btn-sm">+ Add User</button>
          </div>
          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>Username</th>
                  <th>Source Sub</th>
                  <th>Added</th>
                  <th>Activity</th>
                  <th>Actions</th>
                </tr>
              </thead>
              <tbody>
                {watchlist.map(w => (
                  <tr key={w.username}>
                    <td style={{ fontWeight: 600, color: '#e3e1ec' }}>{w.username}</td>
                    <td>{w.subreddit}</td>
                    <td>{w.addedAt}</td>
                    <td>
                      <span className={`badge ${w.activity === 'Active' ? 'badge-replied' : 'badge-nurture'}`}>
                        {w.activity}
                      </span>
                    </td>
                    <td>
                      <button className="btn btn-danger btn-xs">Remove</button>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
