import { useRef, useState } from 'react'
import { AnalysisState } from './AnalysisState'

export function ConversationPanel({ isRecording, onRecordingChange, isMonitoring, onMonitoringChange, onRunDemo, onAdvanceDemo = () => {}, transcript, demos, selectedDemoId, onDemoSelect, isDemoPlaying, demoStep = 0, demoLength = 1 }) {
  const [text, setText] = useState('')
  const [fileName, setFileName] = useState('')
  const [inputError, setInputError] = useState('')
  const uploadRef = useRef(null)
  function handleAudioSelection(event) {
    const file = event.target.files?.[0]
    if (!file) return
    if (!file.type.startsWith('audio/')) { setFileName(''); setInputError('Please select an audio file for transcription.'); return }
    setInputError(''); setFileName(file.name)
  }
  return <section className="panel conversation-panel" aria-labelledby="conversation-heading">
    <div className="panel-title-row"><div><div className="section-kicker">Live monitoring</div><h1 id="conversation-heading">Monitor an in-app conversation</h1><p className="panel-subtitle">ScamShield is analyzing this conversation only while monitoring is active. It cannot silently intercept an ordinary phone or WhatsApp call.</p></div><button className="demo-button" type="button" onClick={onRunDemo}>Replay scenario</button></div>
    <ol className="journey-steps" aria-label="Analysis journey"><li className="active">Monitor</li><li>Assess risk</li><li>Take action</li></ol>
    <div className="demo-mode-control"><label htmlFor="demo-selector">Demo Mode - offline scenarios</label><select id="demo-selector" value={selectedDemoId} onChange={(event) => onDemoSelect(event.target.value)}>{demos.map((demo) => <option value={demo.id} key={demo.id}>{demo.title}</option>)}</select></div>
    <div className="demo-playback"><span>Scenario segment {demoStep + 1} of {demoLength}</span><button type="button" onClick={onAdvanceDemo} disabled={demoStep >= demoLength - 1}>Advance now</button></div>
    <AnalysisState state={inputError ? 'error' : isDemoPlaying ? 'loading' : 'complete'} message={inputError} />
    <div className="control-row"><button className={`mic-button ${isMonitoring ? 'recording' : ''}`} type="button" onClick={() => onMonitoringChange(!isMonitoring)} aria-pressed={isMonitoring}><span aria-hidden="true" className="mic-dot" />{isMonitoring ? 'Stop monitoring' : 'Start monitoring'}</button><button className="secondary-button" type="button" onClick={() => onRecordingChange(!isRecording)} aria-pressed={isRecording}>{isRecording ? 'Stop microphone' : 'Enable microphone'}</button><button className="secondary-button" type="button" onClick={() => uploadRef.current?.click()}>Upload audio</button><input ref={uploadRef} className="visually-hidden" type="file" accept="audio/*" onChange={handleAudioSelection} /></div>
    {isMonitoring && <p className="recording-status" role="status"><span /> Demo Mode - simulated conversation. No real call audio is being captured.</p>}
    {fileName && <p className="upload-status">Selected: {fileName}. Transcription begins when speech services are connected.</p>}
    <label className="input-label" htmlFor="transcript-input">Text analysis input</label><div className="text-input-row"><textarea id="transcript-input" value={text} onChange={(event) => setText(event.target.value)} placeholder="Paste a suspicious message or call transcript..." /><button className="analyze-button" type="button" onClick={onRunDemo}>Run safe demo</button></div>
    <div className="transcript-header"><span>Live transcript</span><span className="live-label"><i /> {isMonitoring ? 'Monitoring' : 'Paused'}</span></div><div className="transcript-feed" aria-live="polite">{transcript.length === 0 && <div className="empty-state"><strong>No transcript yet</strong><span>Start monitoring or select an offline demo scenario.</span></div>}{transcript.map((line) => <article className={`transcript-line ${line.speaker.toLowerCase()}`} key={`${line.time}-${line.text}`}><span className="speaker-avatar">{line.speaker === 'Caller' ? 'C' : 'Y'}</span><div><header><strong>{line.speaker}</strong><time>{line.time}</time></header><p>{line.text}</p></div></article>)}</div>
  </section>
}
