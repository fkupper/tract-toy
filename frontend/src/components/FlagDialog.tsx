import { useEffect, useRef, useState } from 'react'
import type { SignedInApi } from '../api/client'
import { formatText, formatToys } from '../lib/format'

export type FlaggableSupplier = { id: string; name: string | null; toy_count: number }

type Props = {
  api: SignedInApi
  supplier: FlaggableSupplier
  onCancel: () => void
  onFlagged: () => void
}

// Nothing is saved until the user confirms (R32).
export default function FlagDialog({ api, supplier, onCancel, onFlagged }: Props) {
  const dialog = useRef<HTMLDialogElement>(null)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  // Opening it from code, instead of with the "open" attribute, keeps the keyboard
  // inside the dialog and lets Escape close it.
  useEffect(() => {
    const element = dialog.current
    element?.showModal()
    return () => element?.close()
  }, [])

  async function flag() {
    setError('')
    setSaving(true)
    try {
      const { response } = await api.POST('/suppliers/{supplier_id}/flag', {
        params: { path: { supplier_id: supplier.id } },
      })
      if (response.ok) return onFlagged()
    } catch {
      // No answer: show the error below.
    }
    setError('Could not flag this supplier. Try again.')
    setSaving(false)
  }

  return (
    <dialog
      ref={dialog}
      aria-labelledby="flag-title"
      onCancel={(event) => {
        event.preventDefault() // React removes the dialog, not the browser
        if (!saving) onCancel()
      }}
    >
      <article>
        <h2 id="flag-title">Flag {formatText(supplier.name)} for child labor?</h2>
        <p>
          Supplier {supplier.id}. {formatToys(supplier.toy_count)} will be affected.
        </p>
        <p>You can't remove a flag.</p>
        {error && <p role="alert">{error}</p>}
        <footer>
          <button className="secondary" disabled={saving} onClick={onCancel}>
            Cancel
          </button>
          <button disabled={saving} aria-busy={saving} onClick={flag}>
            Flag supplier
          </button>
        </footer>
      </article>
    </dialog>
  )
}
