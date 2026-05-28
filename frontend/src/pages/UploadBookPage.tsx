import { useEffect, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import api from '../api/client'
import type { Genre, Book } from '../api/types'
import { AxiosError } from 'axios'

export default function UploadBookPage() {
  const navigate = useNavigate()
  const [genres, setGenres] = useState<Genre[]>([])
  const [title, setTitle] = useState('')
  const [visibility, setVisibility] = useState('private')
  const [genreIds, setGenreIds] = useState<number[]>([])
  const [file, setFile] = useState<File | null>(null)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  useEffect(() => { api.get<Genre[]>('/library/genres/').then(({ data }) => setGenres(data)) }, [])

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    if (!file) return
    setBusy(true); setError('')
    const form = new FormData()
    form.append('file', file)
    form.append('title', title)
    form.append('visibility', visibility)
    genreIds.forEach((g) => form.append('genres', String(g)))
    try {
      const { data } = await api.post<Book>('/library/books/', form)
      navigate(`/books/${data.slug}`)
    } catch (err) {
      const ax = err as AxiosError<Record<string, string[]>>
      setError(ax.response?.data ? Object.values(ax.response.data).flat().join(' ') : 'Ошибка загрузки.')
    } finally {
      setBusy(false)
    }
  }

  return (
    <div className="card col" style={{ maxWidth: 520, margin: '0 auto' }}>
      <h1>Загрузить книгу</h1>
      <p className="muted">Поддерживаются EPUB, FB2, PDF, TXT (до 50 МБ). Название и метаданные подтянутся автоматически, если оставить пустыми.</p>
      <form onSubmit={submit} className="col">
        <div>
          <label>Файл книги</label>
          <input type="file" accept=".epub,.fb2,.pdf,.txt" onChange={(e) => setFile(e.target.files?.[0] || null)} required />
        </div>
        <div>
          <label>Название (необязательно)</label>
          <input value={title} onChange={(e) => setTitle(e.target.value)} />
        </div>
        <div>
          <label>Видимость</label>
          <select value={visibility} onChange={(e) => setVisibility(e.target.value)}>
            <option value="private">Приватная (только я)</option>
            <option value="public">Публичная (все)</option>
          </select>
        </div>
        <div>
          <label>Жанры</label>
          <select multiple value={genreIds.map(String)}
            onChange={(e) => setGenreIds(Array.from(e.target.selectedOptions, (o) => Number(o.value)))}
            style={{ height: 120 }}>
            {genres.map((g) => <option key={g.id} value={g.id}>{g.name}</option>)}
          </select>
        </div>
        {error && <p className="error">{error}</p>}
        <button disabled={busy}>{busy ? 'Загрузка…' : 'Загрузить'}</button>
      </form>
    </div>
  )
}
