import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../api/client'
import type { ActivityEvent, Paginated } from '../api/types'

export default function FeedPage() {
  const [events, setEvents] = useState<ActivityEvent[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get<Paginated<ActivityEvent>>('/social/feed/')
      .then(({ data }) => setEvents(data.results))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="spinner">Загрузка…</div>

  return (
    <div className="col">
      <h1>Лента активности</h1>
      {events.map((e) => (
        <div key={e.id} className="card row between center">
          <div>
            <Link to={`/users/${e.actor.username}`}><strong>{e.actor.username}</strong></Link>{' '}
            {e.verb_display}{' '}
            {e.book_slug && <Link to={`/books/${e.book_slug}`}>«{e.book_title}»</Link>}
          </div>
          <span className="muted">{new Date(e.created_at).toLocaleDateString('ru')}</span>
        </div>
      ))}
      {events.length === 0 && <p className="muted">Подпишитесь на других читателей, чтобы видеть их активность.</p>}
    </div>
  )
}
