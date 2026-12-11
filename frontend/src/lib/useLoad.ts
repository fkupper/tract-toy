import { useEffect, useState } from 'react'

type Load<T> = () => Promise<{ data?: T }>

type Result<T> =
  | { status: 'loading' }
  | { status: 'failed' }
  | { status: 'loaded'; data: T }

// Loads a screen's data from the API when the screen opens, or when "load" changes.
// Wrap "load" in useCallback, or every render counts as a change. A failure has its own
// status, so that a screen can't mistake it for empty data (R34).
export function useLoad<T>(load: Load<T>): [Result<T>, reload: () => void] {
  const [attempt, setAttempt] = useState(0)
  // Keeps what the result is for, so that an old one is never shown as the current one.
  const [finished, setFinished] = useState<{
    load: Load<T>
    attempt: number
    result: Result<T>
  } | null>(null)

  useEffect(() => {
    let left = false

    async function run() {
      let result: Result<T> = { status: 'failed' }
      try {
        const { data } = await load()
        if (data !== undefined) result = { status: 'loaded', data }
      } catch {
        // No answer from the API: still failed.
      }
      // Ignore it if the user has already moved on to something else.
      if (!left) setFinished({ load, attempt, result })
    }
    run()

    return () => {
      left = true
    }
  }, [load, attempt])

  const isCurrent = finished?.load === load && finished.attempt === attempt
  return [
    isCurrent ? finished.result : { status: 'loading' },
    () => setAttempt(attempt + 1),
  ]
}
