import react from '@vitejs/plugin-react'
import { fileURLToPath } from 'node:url'
import { defineConfig, loadEnv } from 'vite'

const apiProxy = { '/api': { target: 'http://127.0.0.1:8000', changeOrigin: true } }
const frontendDir = fileURLToPath(new URL('.', import.meta.url))
const repoDir = fileURLToPath(new URL('..', import.meta.url))

export default defineConfig(({ mode }) => {
  const rootMap = loadEnv(mode, repoDir, 'VITE_MAPBOX_')
  const frontendMap = loadEnv(mode, frontendDir, 'VITE_MAPBOX_')
  const token = (frontendMap.VITE_MAPBOX_ACCESS_TOKEN ?? rootMap.VITE_MAPBOX_ACCESS_TOKEN)?.trim()
  const style = frontendMap.VITE_MAPBOX_STYLE ?? rootMap.VITE_MAPBOX_STYLE
  return {
    plugins: [react()],
    define: {
      'import.meta.env.VITE_MAPBOX_ACCESS_TOKEN': JSON.stringify(token?.startsWith('pk.') ? token : ''),
      'import.meta.env.VITE_MAPBOX_STYLE': JSON.stringify(style ?? ''),
    },
    server: { host: '127.0.0.1', proxy: apiProxy },
    preview: { proxy: apiProxy },
  }
})
