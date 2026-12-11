import createClient from 'openapi-fetch'
import type { paths } from './schema'

// Paths, parameters and responses are checked against the backend's API spec.
// After changing the backend, update them with: npm run api
export const api = createClient<paths>({ baseUrl: '/api' })

// For everything that needs a token. The API returns 401 if it rejects the token, and
// then the user has to sign in again (R34).
export function createSignedInApi(token: string, onRejected: () => void) {
  const signedInApi = createClient<paths>({
    baseUrl: '/api',
    headers: { Authorization: `Bearer ${token}` },
  })
  signedInApi.use({
    onResponse({ response }) {
      if (response.status === 401) onRejected()
    },
  })
  return signedInApi
}

export type SignedInApi = ReturnType<typeof createSignedInApi>
