import createClient from 'openapi-fetch'
import type { paths } from './schema'

// Paths, parameters and responses are checked against the backend's API spec.
// After changing the backend, update them with: npm run api
export const api = createClient<paths>({ baseUrl: '/api' })
