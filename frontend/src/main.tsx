import { StrictMode } from 'react'
import type { ComponentType } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import OrderWorkspace from './OrderWorkspace.tsx'

function render(Workspace: ComponentType) {
  createRoot(document.getElementById('root')!).render(<StrictMode><Workspace /></StrictMode>)
}

if (window.location.pathname === '/support') {
  void import('./App.tsx').then(({ default: PreviousSupport }) => render(PreviousSupport))
} else render(OrderWorkspace)
