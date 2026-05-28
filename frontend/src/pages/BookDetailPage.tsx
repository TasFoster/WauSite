import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import api from '../api/client'
import type { Book, Review, Shelf, Paginated } from '../api/types'
import { Stars } from '../components/BookCard'
import { useAuth } from '../context/AuthContext'

export default function BookDetailPage() {
  const { slug } = useParams()
  const { user } = useAuth()
  const [book, setBook] = useState<Book | null>(null)
  const [reviews, setReviews] = useState<Review[]>([])
  const [shelves, setShelves] = useState<Shelf[]>([])
  const [rating, setRating] = useState(5)
  const [body, setBody] = useState('')

  const load = () => {
    api.get<Book>(`/library/books/${slug}/`).then(({ data }) => {
      setBook(data)
      api.get<Paginated<Review>>(`/social/reviews/?book=${data.id}`)
        .then((r) => setReviews(r.data.results))
    })
  }
  useEffect(load, [slug])
  useEffect(() => {
    if (user) api.get<Paginated<Shelf>>('/social/shelves/').then(({ data }) => setShelves(data.results))
  }, [user])

  if (!book) return <div className="spinner">Загрузка…</div>

  const submitReview = async (e: React.FormEvent) => {
    e.preventDefault()
    await api.post('/social/reviews/', { book: book.id, rating, body_md: body })
    setBody('')
    load()
  }

  const addToShelf = async (shelfId: number) => {
    await api.post(`/social/shelves/${shelfId}/add_book/`, { book: book.id })
    alert('Добавлено на полку')
  }

  return (
    <div className="col">
      <div className="row wrap" style={{ gap: '2rem' }}>
        <div style={{ width: 200, flexShrink: 0 }}>
          <div className="book-cover">
            {book.cover ? <img src={book.cover} alt={book.title} /> : <span>{book.title}</span>}
          </div>
        </div>
        <div className="col" style={{ flex: 1, minWidth: 280 }}>
          <h1>{book.title}</h1>
          <p className="muted">{book.authors.map((a) => a.name).join(', ')}{book.year ? ` · ${book.year}` : ''}</p>
          <div className="row center">
            <Stars value={book.avg_rating} />
            <span className="muted">{book.avg_rating} ({book.ratings_count})</span>
          </div>
          <div className="row wrap">
            {book.genres.map((g) => <span key={g.id} className="tag">{g.name}</span>)}
            {book.formats?.map((f) => <span key={f} className="tag pill-accent">{f.toUpperCase()}</span>)}
          </div>
          <p>{book.description || 'Описание отсутствует.'}</p>
          <div className="row wrap">
            <Link to={`/read/${book.slug}`} className="btn">📖 Читать</Link>
            {user && shelves.length > 0 && (
              <select onChange={(e) => e.target.value && addToShelf(Number(e.target.value))} defaultValue="">
                <option value="">+ На полку…</option>
                {shelves.map((s) => <option key={s.id} value={s.id}>{s.name}</option>)}
              </select>
            )}
          </div>
        </div>
      </div>

      <section className="col">
        <h2>Рецензии</h2>
        {user && (
          <form onSubmit={submitReview} className="card col">
            <div className="row center">
              <label style={{ margin: 0 }}>Оценка:</label>
              <select value={rating} onChange={(e) => setRating(Number(e.target.value))} style={{ width: 80 }}>
                {[5, 4, 3, 2, 1].map((n) => <option key={n} value={n}>{n}</option>)}
              </select>
            </div>
            <textarea placeholder="Ваше мнение о книге…" value={body} onChange={(e) => setBody(e.target.value)} />
            <button style={{ alignSelf: 'flex-start' }}>Опубликовать рецензию</button>
          </form>
        )}
        {reviews.map((r) => (
          <div key={r.id} className="card">
            <div className="row between">
              <Link to={`/users/${r.user.username}`}><strong>{r.user.username}</strong></Link>
              <Stars value={r.rating} />
            </div>
            <div dangerouslySetInnerHTML={{ __html: r.body_html }} />
          </div>
        ))}
        {reviews.length === 0 && <p className="muted">Пока нет рецензий.</p>}
      </section>
    </div>
  )
}
