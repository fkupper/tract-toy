import { useEffect, useState } from 'react'
import { api } from './api/client'

export default function App() {
  const [status, setStatus] = useState('checking...')

  // The empty list at the end means: run once, when the page opens.
  useEffect(() => {
    async function checkHealth() {
      try {
        const { data } = await api.GET('/health')
        setStatus(data?.status ?? 'error')
      } catch {
        setStatus('not reachable')
      }
    }
    checkHealth()
  }, [])

  return (
    <>
      <h1>FairToy</h1>
      <p>Backend: {status}</p>
    </>
  )
}
