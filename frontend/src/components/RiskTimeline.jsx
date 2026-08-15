export function RiskTimeline({ states, currentStep }) {
  const points = states.slice(0, currentStep + 1).map((state) => state.assessment.score)
  return <section className="panel graph-panel" aria-labelledby="graph-heading"><div className="section-kicker">Risk progression</div><h2 id="graph-heading">Score over this conversation</h2><div className="risk-graph" aria-label={`Risk scores: ${points.join(', ')}`}>{points.map((score, index) => <div className="graph-bar" key={`${index}-${score}`}><span style={{ height: `${Math.max(5, score)}%` }} /><small>{score}</small></div>)}</div><p className="panel-subtitle">Demo Mode uses predefined progression. Live mode only charts analysis returned for actual segments.</p></section>
}
