import { defineConfig } from 'vite';
import react from '@vitejs/plugin-react';

// In development Vite forwards /api/ to the Pi backend, so frontend and API
// share one origin just like in production (no CORS needed).
const backend = process.env.RIFTSORT_BACKEND_URL || 'http://127.0.0.1:8080';

export default defineConfig({
  plugins: [react()],
  server: {
    host: '127.0.0.1',
    // Not Vite's default 5173, so it can run next to other Vite projects
    port: 5174,
    strictPort: true,
    proxy: {
      '/api': { target: backend, ws: true },
    },
  },
  build: {
    // No source maps in production: smaller on the Pi's SD card
    sourcemap: false,
  },
});
