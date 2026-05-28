import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../api/client'
import type { Notification, Paginated } from '../api/types'

export default function NotificationsPage() {
  const [items, setItems] = useState<Notification[]>([])

  const load = () => api.get<Paginated<Notification>>('/notifications/').then(({ data }) => setItems(data.results))
  useEffect(() => { load() }, [])

  const markAll = async () => { await api.post('/notifications/read_all/'); load() }

  return (
    <div className="col">
      <div className="row between center">
        <h1>Уведомления</h1>
        <button className="btn-soft btn-sm" onClick={markAll}>Прочитать все</button>
      </div>
      {items.map((n) => (
        <Link to={n.url || '#'} key={n.id} className="card row between center"
          style={{ opacity: n.is_read ? 0.6 : 1 }}>
          <span>{n.text || n.verb_display}</span>
          <span className="muted">{new Date(n.created_at).toLocaleString('ru')}</span>
        </Link>
      ))}
      {items.length === 0 && <p className="muted">Нет уведомлений.</p>}
    </div>
  )
}
