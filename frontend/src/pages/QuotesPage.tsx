import { useEffect, useState } from 'react'
import api from '../api/client'
import type { Quote, Paginated } from '../api/types'
import { useAuth } from '../context/AuthContext'

export default function QuotesPage() {
  const { user } = useAuth()
  const [quotes, setQuotes] = useState<Quote[]>([])

  const load = () => api.get<Paginated<Quote>>('/reader/quotes/').then(({ data }) => setQuotes(data.results))
  useEffect(() => { load() }, [])

  const like = async (q: Quote) => {
    await api.post(`/reader/quotes/${q.id}/like/`)
    load()
  }

  return (
    <div className="col">
      <h1>Цитаты</h1>
      <div className="book-grid" style={{ gridTemplateColumns: 'repeat(auto-fill, minmax(280px, 1fr))' }}>
        {quotes.map((q) => (
          <div key={q.id} className="card col" style={{ justifyContent: 'space-between' }}>
            <blockquote style={{ fontFamily: 'var(--font-serif)', fontSize: '1.1rem', margin: 0, borderLeft: '3px solid var(--gold)', paddingLeft: '0.8rem' }}>
              «{q.text}»
            </blockquote>
            <div className="row between center">
              <span className="muted">{q.book_title} · {q.user.username}</span>
              <button className="btn-sm btn-soft" disabled={!user} onClick={() => like(q)}>
                ♥ {q.likes_count}
              </button>
            </div>
          </div>
        ))}
      </div>
      {quotes.length === 0 && <p className="muted">Цитат пока нет. Добавляйте их во время чтения!</p>}
    </div>
  )
}
