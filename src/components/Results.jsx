import React from 'react';

export default function Results({ result }) {
  if (!result) return null;
  const isOk = result.verdict === 'ok';

  return (
    <div id="results">
      <div className="stamp-row">
        <div className={`stamp ${isOk ? 'ok' : 'hold'}`}>
          {isOk ? <>CLEARED<br />TO PROCEED</> : <>HOLD<br />ERRORS FOUND</>}
        </div>
        <div className="stamp-copy">
          <h2>{isOk ? 'Draft B/L is OK to proceed' : `${result.error_count} error${result.error_count > 1 ? 's' : ''} found — do not release`}</h2>
          <p>
            {isOk
              ? (result.warning_count > 0
                  ? `${result.warning_count} informational difference(s) found versus the previous shipment — review below, but nothing blocks release.`
                  : 'No discrepancies found across the supplied documents.')
              : `Resolve the highlighted mismatches below before the draft B/L is confirmed.${result.warning_count > 0 ? ` ${result.warning_count} additional informational difference(s) also flagged.` : ''}`}
          </p>
        </div>
      </div>

      {result.categories.map((cat, i) => (
        <div className="category" key={i}>
          <h4>{cat.title}{cat.note && <span className="cat-note"> — {cat.note}</span>}</h4>
          {cat.rows.length > 0 && (
            <div className="col-head">
              <span>Field</span><span>Draft B/L</span><span>Reference</span><span>Status</span>
            </div>
          )}
          {cat.rows.length === 0
            ? <div className="empty-cat">{cat.empty_message}</div>
            : cat.rows.map((r, j) => (
              <div className={`row ${r.status}`} key={j}>
                <div className="field">{r.field}</div>
                <span className={`val ${!r.value_a ? 'empty' : ''}`}>{r.value_a || '—'}</span>
                <span className={`val ${!r.value_b ? 'empty' : ''}`}>{r.value_b || '—'}</span>
                <div className="flag">{r.flag}</div>
              </div>
            ))}
        </div>
      ))}
    </div>
  );
}
