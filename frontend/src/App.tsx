import { useState } from 'react'
import Suppliers from './screens/Suppliers'
import ToyDetail from './screens/ToyDetail'
import Toys from './screens/Toys'
import UserPicker from './screens/UserPicker'
import { createSignedInApi } from './api/client'
import { deleteSession, loadSession, saveSession, type Session } from './lib/session'

export default function App() {
  const [session, setSession] = useState(loadSession)

  function signIn(newSession: Session) {
    saveSession(newSession)
    setSession(newSession)
  }

  function signOut() {
    deleteSession()
    setSession(null)
  }

  if (!session) return <UserPicker onSignIn={signIn} />

  return <SignedInApp session={session} onSignOut={signOut} />
}

type Screen = { name: 'toys' } | { name: 'toy'; toyId: number } | { name: 'suppliers' }

// Everything a user sees is inside this component, so signing out removes it all (R20).
function SignedInApp({ session, onSignOut }: { session: Session; onSignOut: () => void }) {
  const [api] = useState(() => createSignedInApi(session.token, onSignOut))
  const [screen, setScreen] = useState<Screen>({ name: 'toys' })

  return (
    <>
      <nav>
        <ul>
          <li><strong>FairToy</strong></li>
          <li>
            <NavLink current={screen.name === 'toys'} onClick={() => setScreen({ name: 'toys' })}>
              Toys
            </NavLink>
          </li>
          <li>
            <NavLink
              current={screen.name === 'suppliers'}
              onClick={() => setScreen({ name: 'suppliers' })}
            >
              Suppliers
            </NavLink>
          </li>
        </ul>
        <ul>
          <li>{session.finisher_name}</li>
          <li><button className="secondary" onClick={onSignOut}>Sign out</button></li>
        </ul>
      </nav>
      {screen.name === 'toys' && (
        <Toys api={api} onOpenToy={(toyId) => setScreen({ name: 'toy', toyId })} />
      )}
      {screen.name === 'toy' && <ToyDetail api={api} toyId={screen.toyId} />}
      {screen.name === 'suppliers' && <Suppliers api={api} />}
    </>
  )
}

type NavLinkProps = { current: boolean; onClick: () => void; children: string }

// There are no URLs for screens (see "Known state issues" in specs/05-ui.md).
function NavLink({ current, onClick, children }: NavLinkProps) {
  return (
    <a
      href="#"
      aria-current={current ? 'page' : undefined}
      onClick={(event) => {
        event.preventDefault()
        onClick()
      }}
    >
      {children}
    </a>
  )
}
