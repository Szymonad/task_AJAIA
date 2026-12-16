import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter, Route, Routes } from 'react-router-dom'
import './index.css'
import DocList from './pages/DocList'
import Editor from './pages/Editor'
import Login from './pages/Login'
import { RequireUser, SessionProvider } from './session'

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <BrowserRouter>
      <SessionProvider>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/" element={<RequireUser><DocList /></RequireUser>} />
          <Route path="/doc/:id" element={<RequireUser><Editor /></RequireUser>} />
        </Routes>
      </SessionProvider>
    </BrowserRouter>
  </StrictMode>,
)
