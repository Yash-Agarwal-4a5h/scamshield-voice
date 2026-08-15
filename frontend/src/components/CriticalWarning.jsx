export function CriticalWarning({ assessment }) {
  if (!['High', 'Critical'].includes(assessment.level)) return null
  const critical = assessment.level === 'Critical'
  return <section className={`critical-warning ${critical ? 'critical' : 'high'}`} role="alert" aria-live="assertive"><strong>{critical ? 'CRITICAL RISK' : 'HIGH RISK'} - {assessment.score}/100</strong><span>{critical ? 'OTP REQUEST DETECTED - DO NOT SHARE THE CODE.' : 'Pause before acting and independently verify the caller.'}</span><p>ScamShield detected potential social-engineering evidence, not proof of fraud. Use an official contact channel to verify the claim.</p></section>
}
