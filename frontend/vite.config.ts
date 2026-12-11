import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      // /api/health here becomes /health in FastAPI. The browser only talks to
      // this server, so the backend doesn't need CORS.
      '/api': {
        target: process.env.BACKEND_URL ?? 'http://127.0.0.1:8000',
        rewrite: (path) => path.replace(/^\/api/, ''),
      },
    },
  },
})
