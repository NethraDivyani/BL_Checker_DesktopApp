import React, { useState } from 'react';
import { login, register, getApiBase, setApiBase } from '../api';

export default function Login({ onAuthed }) {
  const [mode, setMode] = useState('login');
  const [email, setEmail] = useState('');
  const [fullName, setFullName] = useState('');
  const [password, setPassword] = useState('');
  const [apiBase, setApiBaseState] = useState(getApiBase());
  const [error, setError] = useState('');
  const [busy, setBusy] = useState(false);

  async function submit(e) {
    e.preventDefault();
    setError('');
    setBusy(true);
    setApiBase(apiBase);
    try {
      if (mode === 'login') {
        await login(email, password);
      } else {
        await register(email, fullName, password);
      }
      onAuthed();
    } catch (err) {
      setError(err.message || 'Something went wrong.');
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="auth-screen">
      <div className="auth-card">
        <div className="eyebrow">Manifest Check</div>
        <h1>{mode === 'login' ? 'Sign in' : 'Create your account'}</h1>
        <p className="hint">Connected to your team's central Manifest Check server.</p>

        <form onSubmit={submit}>
          <label>Server address</label>
          <input value={apiBase} onChange={e => setApiBaseState(e.target.value)} placeholder="http://your-server:8000" />

          {mode === 'register' && (
            <>
              <label>Full name</label>
              <input value={fullName} onChange={e => setFullName(e.target.value)} required />
            </>
          )}

          <label>Email</label>
          <input type="email" value={email} onChange={e => setEmail(e.target.value)} required />

          <label>Password</label>
          <input type="password" value={password} onChange={e => setPassword(e.target.value)} required minLength={8} />

          {error && <div className="err-banner">{error}</div>}

          <button className="run-btn" type="submit" disabled={busy} style={{ marginTop: 16, width: '100%' }}>
            {busy ? 'Please wait…' : mode === 'login' ? 'Sign in' : 'Create account'}
          </button>
        </form>

        <button className="link-btn" onClick={() => setMode(mode === 'login' ? 'register' : 'login')}>
          {mode === 'login' ? "First time here? Create an account" : 'Already have an account? Sign in'}
        </button>
      </div>
    </div>
  );
}
