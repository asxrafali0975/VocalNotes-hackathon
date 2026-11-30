import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import './index.css'
import App from './App.jsx'
import { createHttpApi } from './httpApi.js'

if (window.location.protocol !== 'file:') {
  window.pywebview = window.pywebview || {}
  window.pywebview.api = window.pywebview.api || createHttpApi()
}

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <App />
  </StrictMode>,
)
