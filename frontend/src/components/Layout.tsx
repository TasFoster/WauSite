import { useEffect, useState } from 'react'
import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import api, { tokens } from '../api/client'

export default function Layout() {
  const { user, logout } = useAuth()
  const navigate = useNavigate()
  const [q, setQ] = useState('')
  const [unread, setUnread] = useState(0)

  // Live notification badge via WebSocket (falls back silently if unavailable).
  useEffect(() => {
    if (!user) return
    api.get('/notifications/unread_count/').then(({ data }) => setUnread(data.count))
    const proto = location.protocol === 'https:' ? 'wss' : 'ws'
    const ws = new WebSocket(
      `${proto}://${location.host}/ws/notifications/?token=${tokens.access}`,
    )
    ws.onmessage = () => setUnread((n) => n + 1)
    return () => ws.close()
  }, [user])

  const onSearch = (e: React.FormEvent) => {
    e.preventDefault()
    if (q.trim()) navigate(`/search?q=${encodeURIComponent(q)}`)
  }

  return (
    <>
      <nav className="navbar">
        <div className="inner">
          <Link to="/" className="brand">📚 WauSite</Link>
          <NavLink to="/">Каталог</NavLink>
          <NavLink to="/forum">Форум</NavLink>
          <NavLink to="/quotes">Цитаты</NavLink>
          {user && <NavLink to="/feed">Лента</NavLink>}
          {user && <NavLink to="/messages">Чаты</NavLink>}
          <form onSubmit={onSearch} style={{ marginLeft: 'auto', maxWidth: 220 }}>
            <input
              placeholder="Поиск…"
              value={q}
              onChange={(e) => setQ(e.target.value)}
              style={{ padding: '0.35rem 0.6rem' }}
            />
          </form>
          {user ? (
            <>
              <NavLink to="/notifications">
                🔔{unread > 0 && <span className="badge">{unread}</span>}
              </NavLink>
              <NavLink to="/shelves">Полки</NavLink>
              <Link to={`/users/${user.username}`}>{user.username}</Link>
              <button className="btn-sm btn-soft" onClick={() => { logout(); navigate('/') }}>
                Выйти
              </button>
            </>
          ) : (
            <>
              <NavLink to="/login">Войти</NavLink>
              <NavLink to="/register" className="btn btn-sm">Регистрация</NavLink>
            </>
          )}
        </div>
      </nav>
      <main className="container">
        <Outlet />
      </main>
    </>
  )
}
