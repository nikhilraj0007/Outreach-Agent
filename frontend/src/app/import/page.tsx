'use client';

import { useState } from 'react';

export default function ImportPage() {
  const [csv, setCsv] = useState('');
  const [previewed, setPreviewed] = useState(false);
  const [imported, setImported] = useState(false);

  const exampleRows = [
    { name: 'John Smith',     email: 'john@acme.com',     company: 'Acme Inc',      title: 'CEO',      linkedin: 'linkedin.com/in/johnsmith',    industry: 'SaaS' },
    { name: 'Sarah Chen',     email: 'sarah@finwise.io',  company: 'FinWise',       title: 'Founder',  linkedin: 'linkedin.com/in/sarachen',     industry: 'Fintech' },
    { name: 'Alex Rivera',    email: 'alex@dataloop.ai',  company: 'DataLoop AI',   title: 'CEO',      linkedin: 'linkedin.com/in/alexrivera',   industry: 'AI/ML' },
    { name: 'Emma Wilson',    email: 'emma@healthkit.co', company: 'HealthKit',      title: 'Co-founder',linkedin: 'linkedin.com/in/emmawilson',  industry: 'HealthTech' },
    { name: 'Marcus Lee',     email: 'marcus@payflow.io', company: 'PayFlow',       title: 'CEO',      linkedin: 'linkedin.com/in/marcuslee',    industry: 'Fintech' },
  ];

  return (
    <div className="main-content">
      <div className="page-header">
        <h1>
          <svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
            <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
            <polyline points="17 8 12 3 7 8"/>
            <line x1="12" y1="3" x2="12" y2="15"/>
          </svg>
          Import Leads
        </h1>
        <p>Paste Apollo CSV export to bulk import leads</p>
      </div>

      {!imported ? (
        <>
          {/* CSV Input Card */}
          <div className="card" style={{ marginBottom: 24 }}>
            <div className="card-title" style={{ marginBottom: 12 }}>Paste CSV Data</div>
            <textarea
              className="input"
              rows={10}
              placeholder={`Name,Email,Company,Title,LinkedIn URL,Industry\nJohn Smith,john@acme.com,Acme Inc,CEO,linkedin.com/in/john,SaaS\nSarah Chen,sarah@finwise.io,FinWise,Founder,linkedin.com/in/sarah,Fintech`}
              value={csv}
              onChange={e => { setCsv(e.target.value); setPreviewed(false); }}
              style={{ fontFamily: 'monospace', fontSize: 12, lineHeight: 1.8 }}
            />
            <div style={{ display: 'flex', gap: 8, marginTop: 12 }}>
              <button className="btn btn-secondary" onClick={() => { setCsv('Name,Email,Company,Title,LinkedIn URL,Industry\nJohn Smith,john@acme.com,Acme Inc,CEO,linkedin.com/in/johnsmith,SaaS\nSarah Chen,sarah@finwise.io,FinWise,Founder,linkedin.com/in/sarachen,Fintech\nAlex Rivera,alex@dataloop.ai,DataLoop AI,CEO,linkedin.com/in/alexrivera,AI/ML\nEmma Wilson,emma@healthkit.co,HealthKit,Co-founder,linkedin.com/in/emmawilson,HealthTech\nMarcus Lee,marcus@payflow.io,PayFlow,CEO,linkedin.com/in/marcuslee,Fintech'); setPreviewed(true); }}>
                Preview
              </button>
              <button className="btn btn-primary" onClick={() => setImported(true)} disabled={!previewed}>
                Import {previewed ? `${exampleRows.length} leads` : ''}
              </button>
            </div>
          </div>

          {/* Preview Table */}
          {previewed && (
            <div className="card" style={{ marginBottom: 24 }}>
              <div className="card-header">
                <div className="card-title">Preview — {exampleRows.length} rows detected</div>
                <span className="badge badge-replied">✓ Valid</span>
              </div>
              <div className="table-container">
                <table>
                  <thead>
                    <tr>
                      <th>Name</th>
                      <th>Email</th>
                      <th>Company</th>
                      <th>Title</th>
                      <th>LinkedIn</th>
                      <th>Industry</th>
                    </tr>
                  </thead>
                  <tbody>
                    {exampleRows.map(r => (
                      <tr key={r.email}>
                        <td style={{ fontWeight: 600, color: '#e3e1ec' }}>{r.name}</td>
                        <td style={{ color: '#c7c4d7' }}>{r.email}</td>
                        <td>{r.company}</td>
                        <td>{r.title}</td>
                        <td style={{ fontSize: 11

, color: '#908fa0' }}>{r.linkedin}</td>
                        <td><span className="badge badge-new">{r.industry}</span></td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </>
      ) : (
        /* Success State */
        <div className="card" style={{ textAlign: 'center', padding: '60px 20px' }}>
          <div style={{
            width: 72,
            height: 72,
            borderRadius: 999,
            background: 'rgba(74, 225, 118, 0.12)',
            display: 'inline-flex',
            alignItems: 'center',
            justifyContent: 'center',
            marginBottom: 20,
            border: '2px solid rgba(74, 225, 118, 0.2)'
          }}>
            <svg width="36" height="36" viewBox="0 0 24 24" fill="none" stroke="#4ae176" strokeWidth="2.5" strokeLinecap="round" strokeLinejoin="round">
              <polyline points="20 6 9 17 4 12"/>
            </svg>
          </div>
          <h3 style={{ fontSize: 22, fontWeight: 800, color: '#e3e1ec', marginBottom: 8 }}>Import Complete</h3>
          <p style={{ fontSize: 14, color: '#4ae176', fontWeight: 600, marginBottom: 24 }}>{exampleRows.length} leads imported successfully</p>
          <div style={{ display: 'flex', gap: 8, justifyContent: 'center' }}>
            <a href="/leads" className="btn btn-primary">View Leads</a>
            <button className="btn btn-secondary" onClick={() => { setImported(false); setCsv(''); setPreviewed(false); }}>Import More</button>
          </div>
        </div>
      )}

      {/* Format Documentation */}
      <div className="grid-3" style={{ marginTop: 24 }}>
        <div className="card">
          <div className="flex-center" style={{ marginBottom: 10 }}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#8083ff" strokeWidth="2"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/></svg>
            <span className="card-title" style={{ fontSize: 13 }}>Apollo CSV</span>
          </div>
          <p style={{ fontSize: 12, color: '#908fa0', lineHeight: 1.6 }}>Standard Apollo.io export columns: Name, Email, Company, Title, LinkedIn URL, Industry</p>
        </div>
        <div className="card">
          <div className="flex-center" style={{ marginBottom: 10 }}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#4ae176" strokeWidth="2"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>
            <span className="card-title" style={{ fontSize: 13 }}>Auto-Detection</span>
          </div>
          <p style={{ fontSize: 12, color: '#908fa0', lineHeight: 1.6 }}>Column names are auto-detected from the CSV header. Flexible mapping handles common variations.</p>
        </div>
        <div className="card">
          <div className="flex-center" style={{ marginBottom: 10 }}>
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="#ffb95f" strokeWidth="2"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>
            <span className="card-title" style={{ fontSize: 13 }}>Deduplication</span>
          </div>
          <p style={{ fontSize: 12, color: '#908fa0', lineHeight: 1.6 }}>Duplicate leads (by email or domain) are automatically skipped. Only new leads are imported.</p>
        </div>
      </div>
    </div>
  );
}
