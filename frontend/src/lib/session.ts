import type { components } from '../api/schema'

// Who is signed in: the token and the names to show. Kept in localStorage, so
// refreshing the page doesn't sign the user out.
export type Session = components['schemas']['SignedIn']

const KEY = 'session'

export function loadSession(): Session | null {
  const saved = localStorage.getItem(KEY)
  return saved ? JSON.parse(saved) : null
}

export function saveSession(session: Session) {
  localStorage.setItem(KEY, JSON.stringify(session))
}

export function deleteSession() {
  localStorage.removeItem(KEY)
}
