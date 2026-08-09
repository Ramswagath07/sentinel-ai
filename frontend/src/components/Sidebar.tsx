const NAV = [
  { key: 'command', label: 'Live Command Center', icon: '◉', ready: true },
  { key: 'environmental', label: 'Environmental Analytics', icon: '☁', ready: false },
  { key: 'seismic', label: 'Seismic Analytics', icon: '◈', ready: false },
  { key: 'risk', label: 'Risk Intelligence', icon: '▲', ready: false },
  { key: 'health', label: 'Data Health', icon: '⌁', ready: true },
];

export default function Sidebar({
  active,
  onSelect,
}: {
  active: string;
  onSelect: (key: string) => void;
}) {
  return (
    <nav className="w-56 shrink-0 border-r border-[var(--color-line)] bg-[var(--color-panel)] py-4 hidden md:flex md:flex-col">
      <div className="mono text-[10px] uppercase tracking-widest text-[var(--color-ink-faint)] px-4 mb-2">
        Modules
      </div>
      {NAV.map((item) => (
        <button
          key={item.key}
          onClick={() => item.ready && onSelect(item.key)}
          disabled={!item.ready}
          className={`flex items-center gap-2.5 px-4 py-2.5 text-left text-[13px] transition-colors border-l-2 ${
            active === item.key
              ? 'border-[var(--color-amber)] bg-[var(--color-amber)]/5 text-[var(--color-amber)]'
              : item.ready
              ? 'border-transparent text-[var(--color-ink-dim)] hover:text-[var(--color-ink)] hover:bg-white/[0.02]'
              : 'border-transparent text-[var(--color-ink-faint)] cursor-not-allowed'
          }`}
        >
          <span className="mono text-sm">{item.icon}</span>
          <span className="flex-1">{item.label}</span>
          {!item.ready && (
            <span className="mono text-[9px] px-1.5 py-0.5 rounded-sm bg-white/5 text-[var(--color-ink-faint)]">
              soon
            </span>
          )}
        </button>
      ))}

      <div className="mt-auto px-4 pt-4 border-t border-[var(--color-line)] mx-4">
        <p className="mono text-[10px] text-[var(--color-ink-faint)] leading-relaxed">
          Analytical risk indicators &amp; anomaly detection only. This system does not
          predict earthquakes or guarantee disasters.
        </p>
      </div>
    </nav>
  );
}
