import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// Proxy API, media and WebSocket traffic to the Django/Daphne backend on :8000.
export default defineConfig({
  plugins: [react()],
  server: {
    host: '127.0.0.1',
    port: 5173,
    proxy: {
      '/api': 'http://localhost:8000',
      '/media': 'http://localhost:8000',
      '/ws': { target: 'ws://localhost:8000', ws: true },
    },
  },
})
