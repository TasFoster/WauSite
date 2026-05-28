import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../api/client'
import type { Shelf, Paginated } from '../api/types'

const KIND_LABELS: Record<string, string> = {
  want: 'Хочу прочитать', reading: 'Читаю', read: 'Прочитано', custom: 'Своя',
}

export default function MyShelvesPage() {
  const [shelves, setShelves] = useState<Shelf[]>([])
  const [name, setName] = useState('')
  const [kind, setKind] = useState('custom')

  const load = () => api.get<Paginated<Shelf>>('/social/shelves/').then(({ data }) => setShelves(data.results))
  useEffect(() => { load() }, [])

  const createShelf = async (e: React.FormEvent) => {
    e.preventDefault()
    await api.post('/social/shelves/', { name, kind })
    setName('')
    load()
  }

  const removeBook = async (shelfId: number, bookId: number) => {
    await api.post(`/social/shelves/${shelfId}/remove_book/`, { book: bookId })
    load()
  }

  return (
    <div className="col">
      <h1>Мои полки</h1>
      <form onSubmit={createShelf} className="card row center wrap">
        <input placeholder="Название полки" value={name} onChange={(e) => setName(e.target.value)} required style={{ maxWidth: 240 }} />
        <select value={kind} onChange={(e) => setKind(e.target.value)} style={{ maxWidth: 200 }}>
          {Object.entries(KIND_LABELS).map(([k, label]) => <option key={k} value={k}>{label}</option>)}
        </select>
        <button>Создать полку</button>
      </form>

      {shelves.map((s) => (
        <div key={s.id} className="card col">
          <h3>{s.name} <span className="muted">· {KIND_LABELS[s.kind]} · {s.items_count}</span></h3>
          <div className="book-grid">
            {s.items.map((it) => (
              <div key={it.id} className="col" style={{ gap: '0.3rem' }}>
                <Link to={`/books/${it.slug}`} className="book-cover">
                  {it.cover ? <img src={it.cover} alt="" /> : <span>{it.book_title}</span>}
                </Link>
                <button className="btn-sm btn-soft" onClick={() => removeBook(s.id, it.book)}>Убрать</button>
              </div>
            ))}
          </div>
          {s.items.length === 0 && <p className="muted">Полка пуста.</p>}
        </div>
      ))}
      {shelves.length === 0 && <p className="muted">У вас пока нет полок.</p>}
    </div>
  )
}
