import React, { useEffect, useState } from 'react';
import { listChecks } from '../api';

export default function History() {
  const [checks, setChecks] = useState([]);
  const [error, setError] = useState('');

  useEffect(() => {
    listChecks().then(setChecks).catch(err => setError(err.message));
  }, []);

  return (
    <div className="history">
      <h4 className="hist-title">Recent checks (team-wide)</h4>
      {error && <div className="err-banner">{error}</div>}
      {checks.length === 0 && !error && <div className="empty-cat">No checks recorded yet.</div>}
      {checks.map(c => (
        <div key={c.id} className={`hist-row ${c.verdict}`}>
          <span className="hist-id">#{c.id}</span>
          <span className="hist-bl">{c.draft_bl_number || 'No B/L number extracted'}</span>
          <span className="hist-user">{c.user_full_name}</span>
          <span className="hist-date">{new Date(c.created_at).toLocaleString()}</span>
          <span className={`hist-verdict ${c.verdict}`}>{c.verdict === 'ok' ? 'CLEARED' : `HOLD (${c.error_count})`}</span>
        </div>
      ))}
    </div>
  );
}
