import { ThemeToggle } from './ThemeToggle'

export function DashboardHeader({ isDemoMode, isMonitoring, theme, onThemeToggle }) {
  const status = isDemoMode ? 'DEMO MODE - SIMULATED' : isMonitoring ? 'LIVE PROTECTION ACTIVE' : 'PROTECTION OFF'
  return <header className="product-header"><div className="topbar"><a className="brand" href="/" aria-label="ScamShield Voice home"><span className="brand-mark" aria-hidden="true">⌁</span><span><strong>SCAMSHIELD</strong> Voice <small>AI Voice Security Copilot</small></span></a><div className="header-actions"><div className="header-status" aria-label={status}><span className="status-pulse" />{status}</div><ThemeToggle theme={theme} onToggle={onThemeToggle} /></div></div><div className="brand-brief"><div><p className="section-kicker">AI cybersecurity platform</p><h1>SCAMSHIELD VOICE</h1><p>Real-time protection against social engineering and voice scams.</p></div><div className="capability-list"><span>VOICE AI</span><span>EXPLAINABLE RISK</span><span>PRIVACY FIRST</span></div></div><div className="tricolor-rule" aria-hidden="true"><i /><i /><i /></div></header>
}
