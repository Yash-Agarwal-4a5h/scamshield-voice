export function ConversationTimeline({ entries }) {
  return (
    <section className="panel timeline-panel" aria-labelledby="timeline-heading">
      <div className="panel-title-row"><div><div className="section-kicker">Evidence trail</div><h2 id="timeline-heading">Conversation timeline</h2></div><span className="muted-label">Progressive analysis</span></div>
      <p className="panel-subtitle">Review the exact moments that changed the safety assessment.</p>
      <div className="timeline-table" role="table" aria-label="Conversation analysis timeline">
        <div className="timeline-head" role="row"><span>Time</span><span>Speaker / message</span><span>Detection</span><span>Risk</span></div>
        {entries.length === 0 && <div className="empty-state timeline-empty"><strong>No evidence yet</strong><span>Signals and risk contributions will appear as the conversation is analyzed.</span></div>}
        {entries.map((entry) => <div className="timeline-row" role="row" key={`${entry.time}-${entry.message}`}>
          <time>{entry.time}</time><div><strong>{entry.speaker}</strong><p>{entry.message}</p></div><span className={entry.signal ? 'signal-tag' : 'no-signal'}>{entry.signal || '-'}</span><strong className={entry.contribution ? 'contribution' : 'no-signal'}>{entry.contribution ? `+${entry.contribution}` : '-'}</strong>
        </div>)}
      </div>
    </section>
  )
}
