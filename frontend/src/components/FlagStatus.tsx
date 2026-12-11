import { formatText } from '../lib/format'

type Props = {
  supplier: { id: string; name: string | null }
  flagged: boolean
  onFlag: () => void
}

// A supplier is either marked as flagged or has a button to flag it (R30, R31).
export default function FlagStatus({ supplier, flagged, onFlag }: Props) {
  if (flagged) return <mark>Flagged</mark>

  return (
    <button
      // Names can repeat, so the ID tells the buttons apart.
      aria-label={`Flag ${formatText(supplier.name)} (${supplier.id})`}
      onClick={onFlag}
    >
      Flag
    </button>
  )
}
