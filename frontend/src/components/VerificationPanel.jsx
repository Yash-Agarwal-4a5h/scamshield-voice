export function VerificationPanel({ scenarioId }) {
  const unknown = scenarioId !== 'legitimate_bank'
  return <aside className="panel verification-panel" aria-labelledby="verification-heading"><div className="section-kicker">Independent check</div><h2 id="verification-heading">Caller verification</h2><p className={`verification-status ${unknown ? 'unknown' : 'safe'}`}>{unknown ? 'Caller identity could not be independently verified.' : 'No external caller identity claim is being verified in this demo.'}</p><p className="panel-subtitle">Conversation claims are not verified facts. Check a bank card, official app, or trusted organization website yourself.</p></aside>
}
