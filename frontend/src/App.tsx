import { Navigate, Route, Routes } from 'react-router-dom'
import Layout from './components/Layout'
import { useAuth } from './context/AuthContext'
import type { ReactNode } from 'react'

import CatalogPage from './pages/CatalogPage'
import BookDetailPage from './pages/BookDetailPage'
import ReaderPage from './pages/ReaderPage'
import LoginPage from './pages/LoginPage'
import RegisterPage from './pages/RegisterPage'
import ForumPage from './pages/ForumPage'
import ThreadPage from './pages/ThreadPage'
import MessengerPage from './pages/MessengerPage'
import ProfilePage from './pages/ProfilePage'
import FeedPage from './pages/FeedPage'
import QuotesPage from './pages/QuotesPage'
import NotificationsPage from './pages/NotificationsPage'
import UploadBookPage from './pages/UploadBookPage'
import SearchPage from './pages/SearchPage'
import MyShelvesPage from './pages/MyShelvesPage'

function Protected({ children }: { children: ReactNode }) {
  const { user, loading } = useAuth()
  if (loading) return <div className="spinner">Загрузка…</div>
  return user ? <>{children}</> : <Navigate to="/login" replace />
}

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<CatalogPage />} />
        <Route path="/search" element={<SearchPage />} />
        <Route path="/books/:slug" element={<BookDetailPage />} />
        <Route path="/forum" element={<ForumPage />} />
        <Route path="/forum/threads/:slug" element={<ThreadPage />} />
        <Route path="/quotes" element={<QuotesPage />} />
        <Route path="/users/:username" element={<ProfilePage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />

        <Route path="/feed" element={<Protected><FeedPage /></Protected>} />
        <Route path="/shelves" element={<Protected><MyShelvesPage /></Protected>} />
        <Route path="/messages" element={<Protected><MessengerPage /></Protected>} />
        <Route path="/notifications" element={<Protected><NotificationsPage /></Protected>} />
        <Route path="/upload" element={<Protected><UploadBookPage /></Protected>} />
      </Route>
      {/* Reader is full-screen, outside the standard layout */}
      <Route path="/read/:slug" element={<Protected><ReaderPage /></Protected>} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
