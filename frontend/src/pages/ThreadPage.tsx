import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import api from '../api/client'
import type { Thread, Post, Paginated } from '../api/types'
import { useAuth } from '../context/AuthContext'

function PostBody({ post }: { post: Post }) {
  const [revealed, setRevealed] = useState(!post.is_spoiler)
  if (!revealed) {
    return <p className="spoiler" onClick={() => setRevealed(true)}>Спойлер — нажмите, чтобы показать</p>
  }
  return <div dangerouslySetInnerHTML={{ __html: post.body_html }} />
}

export default function ThreadPage() {
  const { slug } = useParams()
  const { user } = useAuth()
  const [thread, setThread] = useState<Thread | null>(null)
  const [posts, setPosts] = useState<Post[]>([])
  const [body, setBody] = useState('')
  const [isSpoiler, setIsSpoiler] = useState(false)

  const loadPosts = (threadId: number) =>
    api.get<Paginated<Post>>(`/forum/posts/?thread=${threadId}`).then(({ data }) => setPosts(data.results))

  useEffect(() => {
    api.get<Thread>(`/forum/threads/${slug}/`).then(({ data }) => {
      setThread(data)
      loadPosts(data.id)
    })
  }, [slug])

  if (!thread) return <div className="spinner">Загрузка…</div>

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    await api.post('/forum/posts/', { thread: thread.id, body_md: body, is_spoiler: isSpoiler })
    setBody(''); setIsSpoiler(false)
    loadPosts(thread.id)
  }

  const vote = async (post: Post, value: number) => {
    const newValue = post.my_vote === value ? 0 : value
    await api.post(`/forum/posts/${post.id}/vote/`, { value: newValue })
    loadPosts(thread.id)
  }

  return (
    <div className="col">
      <Link to="/forum" className="muted">← К форуму</Link>
      <h1>{thread.title}</h1>
      {thread.book_title && (
        <p className="muted">Обсуждение книги: <strong>{thread.book_title}</strong></p>
      )}

      <div className="col">
        {posts.map((p) => (
          <div key={p.id} className="card row" style={{ gap: '0.8rem' }}>
            <div className="col center" style={{ width: 40 }}>
              <button className="btn-sm btn-ghost" onClick={() => vote(p, 1)} style={{ padding: 0 }}>
                {p.my_vote === 1 ? '🔺' : '△'}
              </button>
              <strong>{p.score}</strong>
              <button className="btn-sm btn-ghost" onClick={() => vote(p, -1)} style={{ padding: 0 }}>
                {p.my_vote === -1 ? '🔻' : '▽'}
              </button>
            </div>
            <div style={{ flex: 1 }}>
              <div className="row between">
                <Link to={`/users/${p.author.username}`}><strong>{p.author.username}</strong></Link>
                <span className="muted">{new Date(p.created_at).toLocaleString('ru')}</span>
              </div>
              <PostBody post={p} />
            </div>
          </div>
        ))}
        {posts.length === 0 && <p className="muted">Пока нет сообщений.</p>}
      </div>

      {user ? (
        thread.is_locked ? (
          <p className="muted">🔒 Тема закрыта для новых сообщений.</p>
        ) : (
          <form onSubmit={submit} className="card col">
            <textarea placeholder="Markdown поддерживается…" value={body} onChange={(e) => setBody(e.target.value)} required />
            <label className="row center" style={{ margin: 0 }}>
              <input type="checkbox" style={{ width: 'auto' }} checked={isSpoiler} onChange={(e) => setIsSpoiler(e.target.checked)} />
              <span style={{ marginLeft: 6 }}>Спойлер</span>
            </label>
            <button style={{ alignSelf: 'flex-start' }}>Ответить</button>
          </form>
        )
      ) : (
        <p className="muted"><Link to="/login">Войдите</Link>, чтобы ответить.</p>
      )}
    </div>
  )
}
