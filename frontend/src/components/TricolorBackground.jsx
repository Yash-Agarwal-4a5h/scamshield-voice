import { useEffect, useRef } from 'react'
import { AshokaChakra } from './AshokaChakra'

export function TricolorBackground() {
  const backgroundRef = useRef(null)
  useEffect(() => {
    if (window.matchMedia?.('(pointer: coarse)').matches) return undefined
    let frame = 0
    const update = (event) => {
      cancelAnimationFrame(frame)
      frame = requestAnimationFrame(() => {
        backgroundRef.current?.style.setProperty('--mouse-x', `${event.clientX}px`)
        backgroundRef.current?.style.setProperty('--mouse-y', `${event.clientY}px`)
      })
    }
    window.addEventListener('pointermove', update, { passive: true })
    return () => { cancelAnimationFrame(frame); window.removeEventListener('pointermove', update) }
  }, [])
  return <div className="tricolor-background" ref={backgroundRef} aria-hidden="true"><i className="saffron-glow" /><i className="white-glow" /><i className="green-glow" /><i className="ambient-orb saffron-orb" /><i className="ambient-orb green-orb" /><i className="cursor-tricolor-glow" /><AshokaChakra className="global-chakra" /></div>
}
