import React, { useState } from 'react';
import Login from './components/Login';
import CheckForm from './components/CheckForm';
import History from './components/History';
import { getToken, logout } from './api';

export default function App() {
  const [authed, setAuthed] = useState(!!getToken());
  const [tab, setTab] = useState('check');

  if (!authed) {
    return <Login onAuthed={() => setAuthed(true)} />;
  }

  const fullName = localStorage.getItem('fullName') || '';

  return (
    <div>
      <header>
        <div className="route-line"></div>
        <div className="wrap">
          <div className="header-top">
            <div>
              <div className="eyebrow">Automated Documentation Control</div>
              <h1>Manifest Check</h1>
            </div>
            <div className="header-right">
              <span className="user-chip">{fullName}</span>
              <button className="link-btn light" onClick={() => { logout(); setAuthed(false); }}>Sign out</button>
            </div>
          </div>
          <p>Cross-checks the draft bill of lading against the commercial invoice, container/seal list, and previous B/L — and tells your team whether it's clear to release.</p>
          <div className="tabs">
            <button className={tab === 'check' ? 'tab active' : 'tab'} onClick={() => setTab('check')}>Run a check</button>
            <button className={tab === 'history' ? 'tab active' : 'tab'} onClick={() => setTab('history')}>History</button>
          </div>
        </div>
      </header>

      <div className="wrap">
        {tab === 'check' ? <CheckForm /> : <History />}
      </div>
    </div>
  );
}
