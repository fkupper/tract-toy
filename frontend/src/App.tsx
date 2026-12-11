import { useState } from 'react'
import { deleteSession, loadSession, saveSession, type Session } from './session'
import UserPicker from './UserPicker'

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

  return (
    <>
      <nav>
        <ul>
          <li><strong>FairToy</strong></li>
        </ul>
        <ul>
          <li>{session.user_name}</li>
          <li><button className="secondary" onClick={signOut}>Sign out</button></li>
        </ul>
      </nav>
      <h1>{session.finisher_name}</h1>
    </>
  )
}
