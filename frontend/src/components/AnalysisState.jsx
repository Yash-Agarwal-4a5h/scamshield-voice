export function AnalysisState({ state, message }) {
  if (state === 'error') return <p className="analysis-state error" role="alert">{message}</p>
  if (state === 'loading') return <p className="analysis-state" role="status">Analyzing the next conversation segment…</p>
  return <p className="analysis-state">Assessment complete. Select a scenario or replay it to review the evidence trail.</p>
}
