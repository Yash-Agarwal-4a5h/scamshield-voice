const levelLabels = ['Low', 'Medium', 'High', 'Critical']

export function RiskVisualization({ assessment, previousScore = 0, demoStep = 0, demoLength = 1 }) {
  const scoreStyle = { '--risk-score': `${assessment.score * 3.6}deg` }
  const scoreChange = assessment.score - previousScore

  return (
    <section className="panel risk-panel" aria-labelledby="risk-heading">
      <div className="section-kicker">Step 2 - Assess</div>
      <h2 id="risk-heading">Conversation risk</h2>
      <div className="risk-context"><span>Live segment {demoStep + 1}/{demoLength}</span><span>AI evidence + rules</span></div>
      <div className="risk-visual-wrapper"><div className="risk-orb-wrap"><div className={`risk-orb ${assessment.level.toLowerCase()}`} style={scoreStyle} aria-label={`Risk score ${assessment.score} out of 100, ${assessment.level}`}>
        <div><strong>{assessment.score}</strong><span>/100</span></div>
      </div></div></div>
      <div className="risk-meta"><div className={`risk-badge ${assessment.level.toLowerCase()}`}>{assessment.level.toUpperCase()}</div><div className="language-chip">Language: {assessment.language || 'English'}</div></div>
      <div className="score-change" aria-live="polite">{scoreChange > 0 ? `+${scoreChange} points from the latest signal` : 'Baseline assessment established'}</div>
      <div className="risk-scale" aria-label="Risk scale">
        {levelLabels.map((label) => <span className={label === assessment.level ? 'active' : ''} key={label}>{label}</span>)}
      </div>
      <p className="risk-summary">{assessment.summary}</p>
      <div className="confidence-row"><span>Assessment confidence</span><strong>{assessment.confidence}%</strong></div>
      <div className="confidence-track"><span style={{ width: `${assessment.confidence}%` }} /></div>
    </section>
  )
}
