const signalCatalog = [
  ['Impersonation', 'Claims to represent a trusted organization.'],
  ['Urgency', 'Pressures you to act before you can verify.'],
  ['Credential request', 'Asks for OTPs, PINs, passwords, or CVVs.'],
  ['Financial pressure', 'Pushes a payment, transfer, or account action.'],
  ['Fear or threat', 'Uses threats to create compliance.'],
  ['Suspicious link', 'Requests a click, download, or unknown website.'],
]

export function ThreatSignals({ signals }) {
  return (
    <section className="panel threats-panel" aria-labelledby="threat-heading">
      <div className="panel-title-row">
        <div><div className="section-kicker">Why it matters</div><h2 id="threat-heading">Threat signals</h2></div>
        <span className="signal-count">{signals.length} active</span>
      </div>
      <p className="panel-subtitle threat-intro">Each signal shows the evidence pattern contributing to the assessment.</p>
      <div className="threat-list">
        {signalCatalog.map(([name, fallback]) => {
          const activeSignal = signals.find((item) => item.name === name)
          return <article className={`threat-item ${activeSignal ? 'detected' : ''}`} key={name}>
            <span className="threat-icon" aria-hidden="true">{activeSignal ? '!' : '-'}</span>
            <div><h3>{name}</h3><p>{activeSignal?.explanation || fallback}</p></div>
            <span className={`severity ${activeSignal?.severity?.toLowerCase() || 'clear'}`}>{activeSignal?.severity || 'Clear'}</span>
          </article>
        })}
      </div>
    </section>
  )
}
