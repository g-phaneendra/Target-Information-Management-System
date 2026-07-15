import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'

// https://vite.dev/config/
export default defineConfig({
  plugins: [react()],
  server: {
    host: true, // bind 0.0.0.0 so reviewers on the LAN can reach the dev server too
    proxy: {
      '/api': 'http://localhost:8000',
    },
  },
  preview: {
    host: true,
  },
})
