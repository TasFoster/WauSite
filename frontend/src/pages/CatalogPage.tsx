import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../api/client'
import type { Book, Genre, Paginated } from '../api/types'
import BookCard from '../components/BookCard'
import { useAuth } from '../context/AuthContext'

export default function CatalogPage() {
  const { user } = useAuth()
  const [books, setBooks] = useState<Book[]>([])
  const [genres, setGenres] = useState<Genre[]>([])
  const [genre, setGenre] = useState('')
  const [ordering, setOrdering] = useState('-created_at')
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.get<Genre[]>('/library/genres/').then(({ data }) => setGenres(data))
  }, [])

  useEffect(() => {
    setLoading(true)
    const params: Record<string, string> = { ordering }
    if (genre) params.genre = genre
    api.get<Paginated<Book>>('/library/books/', { params })
      .then(({ data }) => setBooks(data.results))
      .finally(() => setLoading(false))
  }, [genre, ordering])

  return (
    <div className="col">
      <div className="row between center wrap">
        <h1>Библиотека</h1>
        {user && <Link to="/upload" className="btn">+ Загрузить книгу</Link>}
      </div>

      <div className="row wrap center">
        <select value={genre} onChange={(e) => setGenre(e.target.value)} style={{ width: 200 }}>
          <option value="">Все жанры</option>
          {genres.map((g) => <option key={g.id} value={g.slug}>{g.name}</option>)}
        </select>
        <select value={ordering} onChange={(e) => setOrdering(e.target.value)} style={{ width: 200 }}>
          <option value="-created_at">Сначала новые</option>
          <option value="-avg_rating">По рейтингу</option>
          <option value="title">По названию</option>
        </select>
      </div>

      {loading ? (
        <div className="spinner">Загрузка…</div>
      ) : books.length === 0 ? (
        <p className="muted">Книг пока нет. {user && <Link to="/upload">Загрузите первую!</Link>}</p>
      ) : (
        <div className="book-grid">
          {books.map((b) => <BookCard key={b.id} book={b} />)}
        </div>
      )}
    </div>
  )
}
