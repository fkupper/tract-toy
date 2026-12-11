import { useState } from 'react'
import { Navigate, NavLink, Route, Routes, useNavigate } from 'react-router'
import Suppliers from './screens/Suppliers'
import ToyDetail from './screens/ToyDetail'
import Toys from './screens/Toys'
import UserPicker from './screens/UserPicker'
import { createSignedInApi } from './api/client'
import { deleteSession, loadSession, saveSession, type Session } from './lib/session'

export default function App() {
  const [session, setSession] = useState(loadSession)
  const navigate = useNavigate()

  function signIn(newSession: Session) {
    saveSession(newSession)
    setSession(newSession)
    // The URL can still be the previous user's toy.
    navigate('/toys', { replace: true })
  }

  function signOut() {
    deleteSession()
    setSession(null)
  }

  if (!session) return <UserPicker onSignIn={signIn} />

  return <SignedInApp session={session} onSignOut={signOut} />
}

// Everything a user sees is inside this component, so signing out removes it all (R20).
function SignedInApp({ session, onSignOut }: { session: Session; onSignOut: () => void }) {
  const [api] = useState(() => createSignedInApi(session.token, onSignOut))

  return (
    <>
      <nav>
        <ul>
          <li><strong>FairToy</strong></li>
          <li><NavLink to="/toys">Toys</NavLink></li>
          <li><NavLink to="/suppliers">Suppliers</NavLink></li>
        </ul>
        <ul>
          <li>{session.finisher_name}</li>
          <li><button className="secondary" onClick={onSignOut}>Sign out</button></li>
        </ul>
      </nav>
      <Routes>
        <Route path="/toys" element={<Toys api={api} />} />
        <Route path="/toys/:toyId" element={<ToyDetail api={api} />} />
        <Route path="/suppliers" element={<Suppliers api={api} />} />
        <Route path="*" element={<Navigate to="/toys" replace />} />
      </Routes>
    </>
  )
}
