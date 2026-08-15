export function SafetyRecommendation({ recommendation }) {
  return (
    <aside className="panel safety-panel" aria-labelledby="safety-heading">
      <div className="section-kicker">Step 3 · Respond</div><h2 id="safety-heading">Recommended next actions</h2>
      <div className="safety-summary"><span aria-hidden="true">!</span><p>{recommendation.happened}</p></div>
      <div className="safety-actions">
        <section><h3>Do not</h3><ul>{recommendation.doNot.map((item) => <li key={item}>{item}</li>)}</ul></section>
        <section><h3>Do instead</h3><ul>{recommendation.do.map((item) => <li key={item}>{item}</li>)}</ul></section>
      </div>
      <p className="disclaimer">ScamShield provides safety guidance, not a definitive fraud determination.</p>
    </aside>
  )
}
