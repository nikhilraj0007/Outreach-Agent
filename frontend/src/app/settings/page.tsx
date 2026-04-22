'use client';

const integrations = [
  { name: 'Supabase',    envKey: 'SUPABASE_URL',         status: 'missing',   required: true,  icon: '🗄️' },
  { name: 'OpenAI',      envKey: 'OPENAI_API_KEY',       status: 'missing',   required: true,  icon: '🧠' },
  { name: 'Resend',      envKey: 'RESEND_API_KEY',       status: 'missing',   required: true,  icon: '📧' },
  { name: 'Gmail OAuth', envKey: 'GMAIL_REFRESH_TOKEN',  status: 'missing',   required: true,  icon: '📬' },
  { name: 'Reddit API',  envKey: 'REDDIT_CLIENT_ID',     status: 'optional',  required: false, icon: '🔶' },
  { name: 'Google CSE',  envKey: 'GOOGLE_CSE_API_KEY',   status: 'optional',  required: false, icon: '🔍' },
  { name: 'Cal.com',     envKey: 'CALCOM_BOOKING_URL',   status: 'connected', required: false, icon: '📅' },
  { name: 'Sentry',      envKey: 'SENTRY_DSN',           status: 'optional',  required: false, icon: '🛡️' },
];

const systemInfo = [
  { key: 'Version',     value: '1.0.0' },
  { key: 'Environment', value: 'Development' },
  { key: 'Backend',     value: 'FastAPI + Python 3.12' },
  { key: 'Frontend',    value: 'Next.js 15 + React 19' },
  { key: 'Database',    value: 'Supabase (PostgreSQL)' },
  { key: 'Email',       value: 'Resend (transactional)' },
  { key: 'LLM',         value: 'GPT-4o-mini + Nano' },
  { key: 'Kill Switch', value: 'OFF' },
];

function StatusIndicator({ status }: { status: string }) {
  const config: Record<string, { bg: string; color: string; label: string; icon: string }> = {
    connected: { bg: 'rgba(74, 225, 118, 0.12)', color: '#4ae176', label: 'Connected', icon: '✓' },
    missing:   { bg: 'rgba(239, 68, 68, 0.12)',  color: '#ef4444', label: 'Not configured', icon: '✕' },
    optional:  { bg: 'rgba(255, 185, 95, 0.12)', color: '#ffb95f', label: 'Optional',  icon: '△' },
  };
  const c = config[status] || config.missing;
  return (
    <span style={{
      fontSize: 10,
      fontWeight: 700,
      padding: '3px 10px',
      borderRadius: 999,
      background: c.bg,
      color: c.color,
      display: 'inline-flex',
      alignItems: 'center',
      gap: 4,
    }}>
      {c.icon} {c.label}
    </span>
  );
}

export default function SettingsPage() {
  const connectedCount = integrations.filter(i => i.status === 'connected').length;

  return (
    <div className="main-content">
      <div className="page-header">
        <h1>
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <circle cx="12" cy="12" r="3"/>
            <path d="M19.4 15a1.65 1.65 0 0 0 .33 1.82l.06.06a2 2 0 0 1 0 2.83 2 2 0 0 1-2.83 0l-.06-.06a1.65 1.65 0 0 0-1.82-.33 1.65 1.65 0 0 0-1 1.51V21a2 2 0 0 1-2 2 2 2 0 0 1-2-2v-.09A1.65 1.65 0 0 0 9 19.4a1.65 1.65 0 0 0-1.82.33l-.06.06a2 2 0 0 1-2.83 0 2 2 0 0 1 0-2.83l.06-.06A1.65 1.65 0 0 0 4.68 15a1.65 1.65 0 0 0-1.51-1H3a2 2 0 0 1-2-2 2 2 0 0 1 2-2h.09A1.65 1.65 0 0 0 4.6 9a1.65 1.65 0 0 0-.33-1.82l-.06-.06a2 2 0 0 1 0-2.83 2 2 0 0 1 2.83 0l.06.06A1.65 1.65 0 0 0 9 4.68a1.65 1.65 0 0 0 1-1.51V3a2 2 0 0 1 2-2 2 2 0 0 1 2 2v.09a1.65 1.65 0 0 0 1 1.51 1.65 1.65 0 0 0 1.82-.33l.06-.06a2 2 0 0 1 2.83 0 2 2 0 0 1 0 2.83l-.06.06A1.65 1.65 0 0 0 19.4 9a1.65 1.65 0 0 0 1.51 1H21a2 2 0 0 1 2 2 2 2 0 0 1-2 2h-.09a1.65 1.65 0 0 0-1.51 1z"/>
          </svg>
          Settings
        </h1>
        <p>System configuration &amp; integration status</p>
      </div>

      {/* Integration Status Grid */}
      <div className="card" style={{ marginBottom: 24 }}>
        <div className="card-header">
          <div className="card-title">Integration Status</div>
          <span style={{ fontSize: 12, color: '#908fa0' }}>{connectedCount}/{integrations.length} connected</span>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(4, 1fr)', gap: 12 }}>
          {integrations.map(int => (
            <div key={int.name} className="card-glass" style={{ display: 'flex', flexDirection: 'column', gap: 8 }}>
              <div className="flex-between">
                <span style={{ fontSize: 20 }}>{int.icon}</span>
                <StatusIndicator status={int.status} />
              </div>
              <div style={{ fontSize: 14, fontWeight: 700, color: '#e3e1ec' }}>{int.name}</div>
              <div style={{ fontSize: 10, color: '#908fa0', fontFamily: 'monospace' }}>{int.envKey}</div>
            </div>
          ))}
        </div>
      </div>

      {/* Environment Variables Form */}
      <div className="card" style={{ marginBottom: 24 }}>
        <div className="card-title" style={{ marginBottom: 16 }}>Environment Variables</div>
        <div style={{ display: 'grid', gridTemplateColumns: 'repeat(2, 1fr)', gap: 16 }}>
          {[
            { label: 'Supabase URL', key: 'SUPABASE_URL' },
            { label: 'Supabase Anon Key', key: 'SUPABASE_ANON_KEY' },
            { label: 'Supabase Service Key', key: 'SUPABASE_SERVICE_KEY' },
            { label: 'OpenAI API Key', key: 'OPENAI_API_KEY' },
            { label: 'Resend API Key', key: 'RESEND_API_KEY' },
            { label: 'Gmail Refresh Token', key: 'GMAIL_REFRESH_TOKEN' },
          ].map(field => (
            <div key={field.key}>
              <div className="form-label">{field.label}</div>
              <input type="password" className="input" placeholder={field.key} />
            </div>
          ))}
        </div>
        <button className="btn btn-primary" style={{ marginTop: 20, width: '100%' }}>Save Configuration</button>
      </div>

      {/* System Info */}
      <div className="card">
        <div className="card-title" style={{ marginBottom: 12 }}>System Information</div>
        <div className="table-container">
          <table>
            <tbody>
              {systemInfo.map(row => (
                <tr key={row.key}>
                  <td style={{ fontWeight: 600, color: '#e3e1ec', width: '30%' }}>{row.key}</td>
                  <td style={{ color: '#c7c4d7', fontFamily: row.key === 'Kill Switch' ? 'inherit' : 'monospace', fontSize: 12 }}>
                    {row.key === 'Kill Switch' ? (
                      <span style={{ color: '#ef4444', fontWeight: 700, fontFamily: 'var(--font-primary)' }}>🔴 {row.value}</span>
                    ) : (
                      row.value
                    )}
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
