export function ThemeToggle({ theme, onToggle }) {
  return <button className="theme-toggle" type="button" onClick={onToggle} aria-label={`Switch to ${theme === 'dark' ? 'light' : 'dark'} mode`} aria-pressed={theme === 'dark'}><span aria-hidden="true">☀</span><i className={theme === 'dark' ? 'dark' : 'light'} /><span aria-hidden="true">☾</span></button>
}
