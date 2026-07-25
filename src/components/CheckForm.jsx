import React, { useState } from 'react';
import DocCard from './DocCard';
import Results from './Results';
import { runCheck, fileToBase64 } from '../api';

const DOC_DEFS = [
  { key: 'draft', label: 'Draft Bill of Lading', hint: 'The document being checked before release.', required: true },
  { key: 'invoice', label: 'Commercial Invoice', hint: 'Checked against goods description, quantities, weights, parties.' },
  { key: 'containers', label: 'Container & Seal List', hint: 'Checked one-to-one against containers/seals on the draft.' },
  { key: 'previous', label: 'Previous Bill of Lading', hint: "Checked for consistency in standing shipment details." },
];

async function buildDocInput({ text, file }) {
  if (!text?.trim() && !file) return null;
  const input = { text: text || null };
  if (file) {
    input.file_base64 = await fileToBase64(file);
    input.file_media_type = file.type || 'application/octet-stream';
  }
  return input;
}

export default function CheckForm() {
  const [docs, setDocs] = useState({});
  const [busy, setBusy] = useState(false);
  const [statusMsg, setStatusMsg] = useState('');
  const [error, setError] = useState('');
  const [result, setResult] = useState(null);

  function updateDoc(key, value) {
    setDocs(prev => ({ ...prev, [key]: value }));
  }

  async function handleRun() {
    setError('');
    setResult(null);

    const draftInput = docs.draft;
    if (!draftInput || (!draftInput.text?.trim() && !draftInput.file)) {
      setStatusMsg('Draft B/L is required to run a check.');
      return;
    }

    setBusy(true);
    setStatusMsg('Preparing documents…');
    try {
      const payload = {
        draft: (await buildDocInput(docs.draft || {})) || { text: null },
        invoice: await buildDocInput(docs.invoice || {}),
        containers: await buildDocInput(docs.containers || {}),
        previous: await buildDocInput(docs.previous || {}),
      };
      setStatusMsg('Reading documents and running comparison…');
      const data = await runCheck(payload);
      setResult(data);
      setStatusMsg('');
    } catch (err) {
      setError(err.message || 'Something went wrong running the check.');
      setStatusMsg('');
    } finally {
      setBusy(false);
    }
  }

  return (
    <div>
      <div className="grid">
        {DOC_DEFS.map(d => (
          <DocCard
            key={d.key}
            label={d.label}
            hint={d.hint}
            required={d.required}
            onChange={val => updateDoc(d.key, val)}
          />
        ))}
      </div>

      <div className="run-bar">
        <button className="run-btn" onClick={handleRun} disabled={busy}>
          {busy ? 'Running…' : 'Run check'}
        </button>
        <span className="status-line">{statusMsg}</span>
      </div>

      {error && <div className="err-banner">{error}</div>}

      <Results result={result} />
    </div>
  );
}
