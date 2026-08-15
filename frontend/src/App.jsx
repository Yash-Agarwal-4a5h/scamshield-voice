import { useEffect, useRef, useState } from 'react'
import { DashboardHeader } from './components/DashboardHeader'
import { ConversationPanel } from './components/ConversationPanel'
import { RiskVisualization } from './components/RiskVisualization'
import { ThreatSignals } from './components/ThreatSignals'
import { ConversationTimeline } from './components/ConversationTimeline'
import { SafetyRecommendation } from './components/SafetyRecommendation'
import { CriticalWarning } from './components/CriticalWarning'
import { VerificationPanel } from './components/VerificationPanel'
import { RiskTimeline } from './components/RiskTimeline'
import { ProductFooter } from './components/ProductFooter'
import { TricolorBackground } from './components/TricolorBackground'
import { DEMO_SCENARIOS, getDemoLength, getDemoState } from './services/demoAnalysis'

export default function App() {
  const [theme, setTheme] = useState(() => {
    const saved = window.localStorage.getItem('scamshield-theme')
    return saved || (window.matchMedia?.('(prefers-color-scheme: dark)').matches ? 'dark' : 'light')
  })
  const [selectedDemoId, setSelectedDemoId] = useState(DEMO_SCENARIOS[0].id)
  const [demoStep, setDemoStep] = useState(0)
  const [playToken, setPlayToken] = useState(0)
  const [isRecording, setIsRecording] = useState(false)
  const [isMonitoring, setIsMonitoring] = useState(false)
  const microphoneStream = useRef(null)
  const demoLength = getDemoLength(selectedDemoId)
  const dashboard = getDemoState(selectedDemoId, demoStep)
  const previousScore = getDemoState(selectedDemoId, Math.max(0, demoStep - 1)).assessment.score
  const selectedDemo = DEMO_SCENARIOS.find((demo) => demo.id === selectedDemoId) || DEMO_SCENARIOS[0]

  useEffect(() => {
    setDemoStep(0)
    if (!isMonitoring) return undefined
    const timer = window.setInterval(() => setDemoStep((current) => current >= demoLength - 1 ? current : current + 1), 1800)
    return () => window.clearInterval(timer)
  }, [selectedDemoId, playToken, demoLength, isMonitoring])

  useEffect(() => {
    document.documentElement.dataset.theme = theme
    window.localStorage.setItem('scamshield-theme', theme)
  }, [theme])

  function replayDemo() { setDemoStep(0); setIsMonitoring(true); setPlayToken((current) => current + 1) }
  function advanceDemo() { setDemoStep((current) => Math.min(current + 1, demoLength - 1)) }
  async function toggleMicrophone(enable) {
    if (!enable) {
      microphoneStream.current?.getTracks().forEach((track) => track.stop())
      microphoneStream.current = null
      setIsRecording(false)
      return
    }
    if (!navigator.mediaDevices?.getUserMedia) return
    try {
      microphoneStream.current = await navigator.mediaDevices.getUserMedia({ audio: true })
      setIsRecording(true)
    } catch {
      setIsRecording(false)
    }
  }

  return <><TricolorBackground /><main className="app-shell"><DashboardHeader isDemoMode isMonitoring={isMonitoring} theme={theme} onThemeToggle={() => setTheme(theme === 'dark' ? 'light' : 'dark')} /><CriticalWarning assessment={dashboard.assessment} /><section className="privacy-strip" aria-label="Privacy status"><strong>PRIVACY PROTECTION</strong><span>Audio analysis is off by default. Demo Mode uses simulated conversation text — no real call audio.</span></section><section className="dashboard-grid" aria-label="Voice security dashboard"><ConversationPanel isRecording={isRecording} onRecordingChange={toggleMicrophone} isMonitoring={isMonitoring} onMonitoringChange={setIsMonitoring} onRunDemo={replayDemo} onAdvanceDemo={advanceDemo} transcript={dashboard.transcript} demos={DEMO_SCENARIOS} selectedDemoId={selectedDemoId} onDemoSelect={setSelectedDemoId} isDemoPlaying={isMonitoring && demoStep < demoLength - 1} demoStep={demoStep} demoLength={demoLength} /><RiskVisualization assessment={dashboard.assessment} previousScore={previousScore} demoStep={demoStep} demoLength={demoLength} /><ThreatSignals signals={dashboard.signals} /></section><section className="bottom-grid"><ConversationTimeline entries={dashboard.timeline} /><SafetyRecommendation recommendation={dashboard.recommendation} /></section><section className="bottom-grid live-detail-grid"><RiskTimeline states={selectedDemo.states} currentStep={demoStep} /><VerificationPanel scenarioId={selectedDemoId} /></section><ProductFooter /></main></>
}
