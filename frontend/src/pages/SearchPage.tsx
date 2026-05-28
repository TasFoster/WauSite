import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import api from '../api/client'
import type { Book, Thread, PublicUser } from '../api/types'
import BookCard from '../components/BookCard'

interface SearchResults { books: Book[]; threads: Thread[]; users: PublicUser[] }

export default function SearchPage() {
  const [params] = useSearchParams()
  const q = params.get('q') || ''
  const [res, setRes] = useState<SearchResults>({ books: [], threads: [], users: [] })
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (!q) return
    setLoading(true)
    api.get<SearchResults>(`/search/?q=${encodeURIComponent(q)}`)
      .then(({ data }) => setRes(data))
      .finally(() => setLoading(false))
  }, [q])

  if (loading) return <div className="spinner">Поиск…</div>

  return (
    <div className="col">
      <h1>Результаты по «{q}»</h1>

      {res.books.length > 0 && <>
        <h2>Книги</h2>
        <div className="book-grid">{res.books.map((b) => <BookCard key={b.id} book={b} />)}</div>
      </>}

      {res.threads.length > 0 && <>
        <h2>Темы форума</h2>
        {res.threads.map((t) => <Link key={t.id} to={`/forum/threads/${t.slug}`} className="card">{t.title}</Link>)}
      </>}

      {res.users.length > 0 && <>
        <h2>Пользователи</h2>
        {res.users.map((u) => <Link key={u.id} to={`/users/${u.username}`} className="card">{u.username}</Link>)}
      </>}

      {!res.books.length && !res.threads.length && !res.users.length && (
        <p className="muted">Ничего не найдено.</p>
      )}
    </div>
  )
}
