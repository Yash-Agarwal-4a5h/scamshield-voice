const spokes = Array.from({ length: 24 }, (_, index) => index * 15)

export function AshokaChakra({ className = '' }) {
  return <svg className={`ashoka-chakra ${className}`} viewBox="0 0 100 100" aria-hidden="true" focusable="false"><circle cx="50" cy="50" r="45" fill="none" /><circle cx="50" cy="50" r="5" />{spokes.map((angle) => <line key={angle} x1="50" y1="12" x2="50" y2="45" transform={`rotate(${angle} 50 50)`} />)}</svg>
}
