import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import api from '../api/client'
import type { Section, Thread, Paginated } from '../api/types'
import { useAuth } from '../context/AuthContext'

export default function ForumPage() {
  const { user } = useAuth()
  const [sections, setSections] = useState<Section[]>([])
  const [threads, setThreads] = useState<Thread[]>([])
  const [activeSection, setActiveSection] = useState<number | null>(null)
  const [showForm, setShowForm] = useState(false)
  const [title, setTitle] = useState('')
  const [sectionId, setSectionId] = useState<number | ''>('')

  const loadThreads = (section: number | null) => {
    const params = section ? `?section=${section}` : ''
    api.get<Paginated<Thread>>(`/forum/threads/${params}`).then(({ data }) => setThreads(data.results))
  }

  useEffect(() => {
    api.get<Section[]>('/forum/sections/').then(({ data }) => {
      setSections(data)
      if (data[0]) setSectionId(data[0].id)
    })
    loadThreads(null)
  }, [])

  const createThread = async (e: React.FormEvent) => {
    e.preventDefault()
    const { data } = await api.post<Thread>('/forum/threads/', { section: sectionId, title })
    setTitle(''); setShowForm(false)
    window.location.href = `/forum/threads/${data.slug}`
  }

  return (
    <div className="col">
      <div className="row between center">
        <h1>Форум</h1>
        {user && <button onClick={() => setShowForm((s) => !s)}>+ Новая тема</button>}
      </div>

      {showForm && (
        <form onSubmit={createThread} className="card col">
          <select value={sectionId} onChange={(e) => setSectionId(Number(e.target.value))}>
            {sections.map((s) => <option key={s.id} value={s.id}>{s.title}</option>)}
          </select>
          <input placeholder="Заголовок темы" value={title} onChange={(e) => setTitle(e.target.value)} required />
          <button style={{ alignSelf: 'flex-start' }}>Создать</button>
        </form>
      )}

      <div className="row wrap">
        <button className={`btn-sm ${activeSection === null ? '' : 'btn-soft'}`}
          onClick={() => { setActiveSection(null); loadThreads(null) }}>Все</button>
        {sections.map((s) => (
          <button key={s.id} className={`btn-sm ${activeSection === s.id ? '' : 'btn-soft'}`}
            onClick={() => { setActiveSection(s.id); loadThreads(s.id) }}>
            {s.title} <span className="muted">({s.threads_count})</span>
          </button>
        ))}
      </div>

      <div className="col">
        {threads.map((t) => (
          <Link to={`/forum/threads/${t.slug}`} key={t.id} className="card row between center">
            <div>
              {t.is_pinned && <span className="tag pill-accent">📌</span>}{' '}
              <strong>{t.title}</strong>
              <div className="muted">{t.author.username}{t.book_title ? ` · 📕 ${t.book_title}` : ''}</div>
            </div>
            <div className="muted">{t.posts_count} ответов · {t.views_count} 👁</div>
          </Link>
        ))}
        {threads.length === 0 && <p className="muted">Тем пока нет.</p>}
      </div>
    </div>
  )
}
