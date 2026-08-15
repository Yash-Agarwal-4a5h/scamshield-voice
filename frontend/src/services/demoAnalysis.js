// Offline-only demo data. This module has no API, microphone, database, or network dependency.
const signal = (name, severity, explanation) => ({ name, severity, explanation })

function scenario(id, title, language, segments, recommendation) {
  return { id, title, language, recommendation, states: segments.map((entry, index) => buildState(segments.slice(0, index + 1), index, language, recommendation)) }
}

function buildState(segments, step, language, recommendation) {
  const latest = segments.at(-1)
  const signals = [...new Map(segments.flatMap((segment) => segment.signals).map((item) => [item.name, item])).values()]
  return {
    step,
    assessment: { ...latest.assessment, language },
    transcript: segments.map(({ time, speaker, text }) => ({ time, speaker, text })),
    signals,
    timeline: segments.map(({ time, speaker, text, timelineSignal = '', contribution = 0 }) => ({ time, speaker, message: text, signal: timelineSignal, contribution })),
    recommendation,
  }
}

export const DEMO_SCENARIOS = [
  scenario('bank_otp', 'Bank OTP scam', 'English', [
    { time: '00:00', speaker: 'You', text: 'Hello, who is calling?', signals: [], assessment: { score: 0, level: 'Low', confidence: 0, summary: 'Waiting for conversation evidence.' } },
    { time: '00:04', speaker: 'Caller', text: 'I am calling from your bank security department.', signals: [signal('Impersonation', 'High', 'Claims to represent a bank security department.')], timelineSignal: 'Impersonation', contribution: 12, assessment: { score: 12, level: 'Low', confidence: 71, summary: 'The caller claims to represent a trusted bank.' } },
    { time: '00:11', speaker: 'Caller', text: 'We detected suspicious activity on your account.', signals: [signal('Urgency', 'Medium', 'Uses suspicious-activity pressure.')], timelineSignal: 'Urgency', contribution: 18, assessment: { score: 30, level: 'Medium', confidence: 83, summary: 'The caller adds pressure around suspicious activity.' } },
    { time: '00:16', speaker: 'Caller', text: "If you don't verify it within ten minutes, your account will be blocked.", signals: [signal('Fear or threat', 'High', 'Threatens account blocking.')], timelineSignal: 'Threat', contribution: 31, assessment: { score: 61, level: 'High', confidence: 91, summary: 'A deadline and account-blocking threat raise the risk.' } },
    { time: '00:22', speaker: 'Caller', text: 'Please tell me the OTP you just received.', signals: [signal('OTP request', 'Critical', 'Requests a sensitive one-time password.')], timelineSignal: 'OTP request', contribution: 33, assessment: { score: 94, level: 'Critical', confidence: 96, summary: 'An OTP request under bank impersonation and pressure is a critical scam pattern.' } },
  ], { happened: 'The caller impersonates a bank and asks for an OTP under pressure.', doNot: ['Do not share an OTP, PIN, password, CVV, or account details.', 'Do not act because of an account-blocking threat.'], do: ['End the call and contact your bank through its official number.', 'If information was shared, contact your bank immediately.'] }),
  scenario('kyc_fraud', 'Fake KYC scam', 'Hinglish', [
    { time: '00:00', speaker: 'You', text: 'Hello, who is speaking?', signals: [], assessment: { score: 0, level: 'Low', confidence: 0, summary: 'Waiting for conversation evidence.' } },
    { time: '00:05', speaker: 'Caller', text: 'Madam, I am from your bank KYC department.', signals: [signal('Impersonation', 'High', 'Claims to be from a bank KYC department.')], timelineSignal: 'Impersonation', contribution: 20, assessment: { score: 20, level: 'Low', confidence: 70, summary: 'The caller claims a bank KYC identity.' } },
    { time: '00:12', speaker: 'Caller', text: 'Aapka KYC expire ho gaya hai, abhi verify kariye.', signals: [signal('Identity verification pressure', 'Medium', 'Pressures identity verification during the call.'), signal('Urgency', 'Medium', 'Pushes immediate action.')], timelineSignal: 'KYC pressure', contribution: 30, assessment: { score: 50, level: 'Medium', confidence: 86, summary: 'The caller applies pressure to complete KYC verification immediately.' } },
    { time: '00:20', speaker: 'Caller', text: 'Is link par click karke details submit kariye.', signals: [signal('Suspicious link', 'Medium', 'Directs the user to an unverified link.')], timelineSignal: 'Suspicious link', contribution: 15, assessment: { score: 65, level: 'High', confidence: 92, summary: 'Impersonation, pressured KYC, and an unverified link are high-risk indicators.' } },
  ], { happened: 'The caller uses a fake KYC claim and link to pressure you into sharing details.', doNot: ['OTP, PIN, password, CVV ya verification code share na karein.', 'Unknown link par click karke details submit na karein.'], do: ['Call band karke bank se official number par contact karein.', 'KYC status sirf official banking app ya website par verify karein.'] }),
  scenario('job_scam', 'Job scam', 'Hinglish', [
    { time: '00:00', speaker: 'You', text: 'Hello, I applied for a role online.', signals: [], assessment: { score: 0, level: 'Low', confidence: 0, summary: 'Waiting for conversation evidence.' } },
    { time: '00:06', speaker: 'Caller', text: 'Congratulations sir, aap job ke liye selected ho gaye ho.', signals: [], assessment: { score: 10, level: 'Low', confidence: 45, summary: 'A job-selection claim alone is not enough to determine risk.' } },
    { time: '00:13', speaker: 'Caller', text: 'Registration ke liye 1500 rupees bhejne honge.', signals: [signal('Financial pressure', 'High', 'Requests a registration payment.')], timelineSignal: 'Financial request', contribution: 20, assessment: { score: 30, level: 'Medium', confidence: 79, summary: 'The caller requests money as a condition of job registration.' } },
    { time: '00:21', speaker: 'Caller', text: 'Payment abhi karo, warna selection cancel ho jayega.', signals: [signal('Urgency', 'Medium', 'Uses a deadline to force payment.'), signal('Fear or threat', 'High', 'Threatens cancellation.')], timelineSignal: 'Urgency / threat', contribution: 40, assessment: { score: 70, level: 'High', confidence: 91, summary: 'A job-fee request combined with urgency and cancellation pressure is high risk.' } },
  ], { happened: 'The caller asks for money to secure a job and threatens to cancel the selection.', doNot: ['Registration fee ya payment pressure mein na bhejein.', 'Unverified recruiter ko financial details na dein.'], do: ['Company careers page se role aur recruiter independently verify karein.', 'Offer ke liye payment maanga jaaye to official HR channel se confirm karein.'] }),
  scenario('delivery_scam', 'Delivery scam', 'English', [
    { time: '00:00', speaker: 'You', text: 'Hi, what is this call about?', signals: [], assessment: { score: 0, level: 'Low', confidence: 0, summary: 'Waiting for conversation evidence.' } },
    { time: '00:04', speaker: 'Caller', text: 'I am from the delivery company. Your parcel is waiting.', signals: [signal('Impersonation', 'High', 'Claims to represent a delivery company.')], timelineSignal: 'Impersonation', contribution: 20, assessment: { score: 20, level: 'Low', confidence: 68, summary: 'The caller claims a delivery-company identity.' } },
    { time: '00:10', speaker: 'Caller', text: 'Click this link now to pay a small redelivery charge.', signals: [signal('Suspicious link', 'Medium', 'Requests a click on an unverified link.'), signal('Financial pressure', 'High', 'Requests a payment.')], timelineSignal: 'Link / payment', contribution: 35, assessment: { score: 55, level: 'Medium', confidence: 86, summary: 'A delivery claim is paired with a link and payment request.' } },
    { time: '00:17', speaker: 'Caller', text: 'Pay immediately or the parcel will be returned.', signals: [signal('Urgency', 'Medium', 'Demands immediate payment.'), signal('Fear or threat', 'High', 'Threatens a delivery loss.')], timelineSignal: 'Urgency / threat', contribution: 35, assessment: { score: 90, level: 'Critical', confidence: 94, summary: 'Impersonation, a payment link, and delivery-loss pressure indicate a critical scam pattern.' } },
  ], { happened: 'The caller uses a delivery pretext to push a link and payment under pressure.', doNot: ['Do not click the link or pay through an unsolicited call.', 'Do not give card or account details to the caller.'], do: ['Check delivery status only through the official app or website.', 'Contact the delivery company using a verified support channel.'] }),
  scenario('investment_scam', 'Investment scam', 'English', [
    { time: '00:00', speaker: 'You', text: 'What is this investment call about?', signals: [], assessment: { score: 0, level: 'Low', confidence: 0, summary: 'Waiting for conversation evidence.' } },
    { time: '00:05', speaker: 'Caller', text: 'I am a senior advisor from a guaranteed returns platform.', signals: [signal('Impersonation', 'High', 'Claims an investment-advisor identity.')], timelineSignal: 'Impersonation', contribution: 20, assessment: { score: 20, level: 'Low', confidence: 65, summary: 'The caller claims a financial-advisor identity.' } },
    { time: '00:12', speaker: 'Caller', text: 'Transfer money today to secure the guaranteed return.', signals: [signal('Financial pressure', 'High', 'Requests a financial transfer.'), signal('Urgency', 'Medium', 'Pushes immediate action.')], timelineSignal: 'Transfer pressure', contribution: 35, assessment: { score: 55, level: 'Medium', confidence: 85, summary: 'A financial transfer is being pushed with urgency.' } },
    { time: '00:19', speaker: 'Caller', text: 'Use crypto so the payment can be processed privately.', signals: [signal('Unusual payment method', 'High', 'Requests cryptocurrency payment.'), signal('Secrecy', 'Medium', 'Frames the action as private.')], timelineSignal: 'Crypto / secrecy', contribution: 35, assessment: { score: 90, level: 'Critical', confidence: 94, summary: 'Urgent investment pressure and a crypto payment request are critical indicators.' } },
  ], { happened: 'The caller pressures you to transfer money through an unusual payment method.', doNot: ['Do not send money, cryptocurrency, or wallet details to an unsolicited caller.', 'Do not rely on a claim of guaranteed returns.'], do: ['Verify the firm through a relevant official regulator before investing.', 'Discuss unexpected investment offers with a trusted adviser.'] }),
  scenario('legitimate_bank', 'Legitimate bank support', 'English', [
    { time: '00:00', speaker: 'You', text: 'I cannot see my recent transaction in the app.', signals: [], assessment: { score: 0, level: 'Low', confidence: 0, summary: 'Waiting for conversation evidence.' } },
    { time: '00:06', speaker: 'Support', text: 'I can help you check it. Please open your banking app and use its in-app support option.', signals: [], assessment: { score: 0, level: 'Low', confidence: 70, summary: 'No configured social-engineering signal is detected.' } },
    { time: '00:14', speaker: 'Support', text: 'We will never ask you for your OTP, PIN, or password. Contact the number on your card if you need more help.', signals: [], assessment: { score: 0, level: 'Low', confidence: 90, summary: 'The support guidance directs you to official channels and warns against credential sharing.' } },
  ], { happened: 'This conversation currently appears consistent with safe bank-support guidance.', doNot: ['Do not share credentials with anyone, even when support appears legitimate.', 'Do not rely on this prototype as definitive proof of safety.'], do: ['Continue using official in-app support or the number on your bank card.', 'Verify anything unexpected through an official channel.'] }),
]

export function getDemoState(demoId, step) {
  const selected = DEMO_SCENARIOS.find((item) => item.id === demoId) || DEMO_SCENARIOS[0]
  return selected.states[Math.min(step, selected.states.length - 1)]
}

export function getDemoLength(demoId) {
  return (DEMO_SCENARIOS.find((item) => item.id === demoId) || DEMO_SCENARIOS[0]).states.length
}
