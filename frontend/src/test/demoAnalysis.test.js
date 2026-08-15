import { describe, expect, it } from 'vitest'
import { DEMO_SCENARIOS, getDemoLength, getDemoState } from '../services/demoAnalysis'

describe('offline demo scenarios', () => {
  it('includes the live demo scenarios', () => {
    expect(DEMO_SCENARIOS.map((scenario) => scenario.id)).toEqual(['bank_otp', 'kyc_fraud', 'job_scam', 'delivery_scam', 'investment_scam', 'legitimate_bank'])
  })

  it('escalates the deterministic bank OTP demo to critical intervention', () => {
    const finalState = getDemoState('bank_otp', getDemoLength('bank_otp') - 1)
    expect(finalState.assessment.score).toBe(94)
    expect(finalState.assessment.level).toBe('Critical')
    expect(finalState.signals.some((signal) => signal.name === 'OTP request')).toBe(true)
  })

  it.each(DEMO_SCENARIOS.map((scenario) => [scenario.id]))('%s progresses to a final timeline and explanation', (demoId) => {
    const finalState = getDemoState(demoId, getDemoLength(demoId) - 1)

    expect(finalState.transcript.length).toBeGreaterThan(1)
    expect(finalState.timeline.length).toBe(finalState.transcript.length)
    expect(finalState.assessment.summary).not.toHaveLength(0)
    expect(finalState.recommendation.do.length).toBeGreaterThan(0)
  })

  it('keeps the legitimate support demo low risk', () => {
    const finalState = getDemoState('legitimate_bank', getDemoLength('legitimate_bank') - 1)

    expect(finalState.assessment.score).toBe(0)
    expect(finalState.signals).toEqual([])
  })
})
