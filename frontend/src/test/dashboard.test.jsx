import { fireEvent, render, screen } from '@testing-library/react'
import { describe, expect, it, vi } from 'vitest'
import { readFileSync } from 'node:fs'
import { resolve } from 'node:path'
import { AnalysisState } from '../components/AnalysisState'
import { ConversationPanel } from '../components/ConversationPanel'
import { RiskVisualization } from '../components/RiskVisualization'
import { DEMO_SCENARIOS } from '../services/demoAnalysis'
import App from '../App'

const styles = readFileSync(resolve(process.cwd(), 'src/styles.css'), 'utf8')

describe('dashboard components', () => {
  it('renders critical risk details and detected language', () => {
    render(<RiskVisualization assessment={{ score: 92, level: 'Critical', confidence: 96, language: 'Hinglish', summary: 'Multiple scam signals were detected.' }} />)

    expect(screen.getByLabelText(/risk score 92 out of 100/i)).toBeInTheDocument()
    expect(screen.getByText('CRITICAL')).toBeInTheDocument()
    expect(screen.getByText('Language: Hinglish')).toBeInTheDocument()
  })

  it.each([0, 65, 94])('keeps risk score %s visible above the risk ring', (score) => {
    render(<RiskVisualization assessment={{ score, level: score >= 80 ? 'Critical' : score >= 60 ? 'High' : 'Low', confidence: 80, language: 'English', summary: 'Assessment update.' }} />)
    expect(screen.getByText(String(score))).toBeVisible()
  })

  it('shows loading and error states accessibly', () => {
    const { rerender } = render(<AnalysisState state="loading" />)
    expect(screen.getByRole('status')).toHaveTextContent('Analyzing')
    rerender(<AnalysisState state="error" message="Audio analysis failed." />)
    expect(screen.getByRole('alert')).toHaveTextContent('Audio analysis failed.')
  })

  it('selects an offline demo and reports invalid audio input', () => {
    const onDemoSelect = vi.fn()
    render(<ConversationPanel isRecording={false} onRecordingChange={vi.fn()} onRunDemo={vi.fn()} transcript={[]} demos={DEMO_SCENARIOS} selectedDemoId="bank_otp" onDemoSelect={onDemoSelect} isDemoPlaying={false} />)

    fireEvent.change(screen.getByLabelText(/demo mode/i), { target: { value: 'job_scam' } })
    expect(onDemoSelect).toHaveBeenCalledWith('job_scam')

    const input = document.querySelector('input[type="file"]')
    fireEvent.change(input, { target: { files: [new File(['text'], 'notes.txt', { type: 'text/plain' })] } })
    expect(screen.getByRole('alert')).toHaveTextContent('Please select an audio file')
  })

  it('retains responsive dashboard breakpoints in CSS', () => {
    expect(styles).toContain('@media (max-width: 1160px)')
    expect(styles).toContain('@media (max-width: 720px)')
  })

  it('applies and persists the global theme from the header toggle', () => {
    window.localStorage.setItem('scamshield-theme', 'light')
    render(<App />)

    fireEvent.click(screen.getByLabelText(/switch to dark mode/i))
    expect(document.documentElement.dataset.theme).toBe('dark')
    expect(window.localStorage.getItem('scamshield-theme')).toBe('dark')
  })
})
