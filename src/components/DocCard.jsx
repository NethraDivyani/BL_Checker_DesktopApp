import React, { useRef, useState } from 'react';

export default function DocCard({ label, hint, required, onChange }) {
  const fileInputRef = useRef(null);
  const [fileName, setFileName] = useState('');
  const [text, setText] = useState('');

  function handleTextChange(e) {
    setText(e.target.value);
    onChange({ text: e.target.value, file: null });
  }

  function handleFileChange(e) {
    const file = e.target.files[0];
    setFileName(file ? file.name : '');
    onChange({ text, file: file || null });
  }

  return (
    <div className="doc-card">
      <h3>{label} {required && <span className="doc-tag">REQUIRED</span>}</h3>
      <p className="hint">{hint}</p>
      <textarea placeholder={`Paste ${label.toLowerCase()} text here...`} value={text} onChange={handleTextChange} />
      <div className="or-div">— or —</div>
      <div className="file-row">
        <button type="button" className="file-btn" onClick={() => fileInputRef.current.click()}>
          Upload scan / PDF
        </button>
        <input ref={fileInputRef} type="file" accept="image/*,.pdf" onChange={handleFileChange} style={{ display: 'none' }} />
        <span className="file-name">{fileName}</span>
      </div>
    </div>
  );
}
