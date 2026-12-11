import { useEffect, useState } from 'react'
import { api } from '../api/client'
import type { components } from '../api/schema'
import type { Session } from '../lib/session'

type User = components['schemas']['UserOption']

export default function UserPicker({ onSignIn }: { onSignIn: (session: Session) => void }) {
  const [users, setUsers] = useState<User[] | null>(null) // null until they load
  const [error, setError] = useState('')
  const [signingIn, setSigningIn] = useState(false)

  // The empty list at the end means: run once, when the screen opens.
  useEffect(() => {
    async function loadUsers() {
      try {
        const { data } = await api.GET('/users')
        if (data) setUsers(data)
        else setError('Could not load the users.')
      } catch {
        setError('Could not load the users.')
      }
    }
    loadUsers()
  }, [])

  async function signIn(user: User) {
    setError('')
    setSigningIn(true)
    try {
      const { data } = await api.POST('/sessions', { body: { user_id: user.id } })
      if (data) onSignIn(data)
      else setError(`Could not sign in as ${user.name}.`)
    } catch {
      setError(`Could not sign in as ${user.name}.`)
    } finally {
      setSigningIn(false)
    }
  }

  return (
    <>
      <h1>FairToy</h1>
      <p>Pick a user to sign in.</p>
      {error && <p role="alert">{error}</p>}
      {!users && !error && <p aria-busy="true">Loading users</p>}
      {users?.length === 0 && <p>There are no users yet. Run the import first.</p>}
      {users && users.length > 0 && (
        <table>
          <thead>
            <tr>
              <th>User</th>
              <th>Finisher</th>
              <th></th>
            </tr>
          </thead>
          <tbody>
            {users.map((user) => (
              <tr key={user.id}>
                <td>{user.name}</td>
                <td>{user.finisher_name}</td>
                <td>
                  <button
                    disabled={signingIn}
                    aria-label={`Sign in as ${user.name}`}
                    onClick={() => signIn(user)}
                  >
                    Sign in
                  </button>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </>
  )
}
