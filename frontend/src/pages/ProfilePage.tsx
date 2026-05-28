import { useEffect, useState } from 'react'
import { useNavigate, useParams } from 'react-router-dom'
import api from '../api/client'
import type { User, Review, Paginated } from '../api/types'
import { useAuth } from '../context/AuthContext'

export default function ProfilePage() {
  const { username } = useParams()
  const { user: me } = useAuth()
  const navigate = useNavigate()
  const [profile, setProfile] = useState<User | null>(null)
  const [reviews, setReviews] = useState<Review[]>([])

  const load = () => {
    api.get<User>(`/auth/users/${username}/`).then(({ data }) => {
      setProfile(data)
      api.get<Paginated<Review>>(`/social/reviews/?user=${data.id}`).then((r) => setReviews(r.data.results))
    })
  }
  useEffect(load, [username])

  if (!profile) return <div className="spinner">Загрузка…</div>
  const isMe = me?.id === profile.id

  const toggleFollow = async () => {
    await api.post(`/auth/users/${profile.username}/${profile.is_following ? 'unfollow' : 'follow'}/`)
    load()
  }

  const startChat = async () => {
    const { data } = await api.post('/messenger/conversations/start_direct/', { user: profile.id })
    if (data) navigate('/messages')
  }

  return (
    <div className="col">
      <div className="card row center wrap" style={{ gap: '1.5rem' }}>
        <div className="book-cover" style={{ width: 90, height: 90, borderRadius: '50%', aspectRatio: '1' }}>
          {profile.avatar ? <img src={profile.avatar} alt="" /> : <span>{profile.username[0].toUpperCase()}</span>}
        </div>
        <div className="col" style={{ flex: 1, gap: '0.3rem' }}>
          <h1 style={{ margin: 0 }}>{profile.username} {profile.is_verified && '✓'}</h1>
          <p className="muted" style={{ margin: 0 }}>{profile.bio || 'Нет описания'}</p>
          <div className="row">
            <span className="muted">{profile.followers_count} подписчиков</span>
            <span className="muted">{profile.following_count} подписок</span>
            {profile.reading_goal > 0 && <span className="tag pill-accent">Цель: {profile.reading_goal} книг/год</span>}
          </div>
        </div>
        {!isMe && me && (
          <div className="col">
            <button onClick={toggleFollow} className={profile.is_following ? 'btn-soft' : ''}>
              {profile.is_following ? 'Отписаться' : 'Подписаться'}
            </button>
            <button className="btn-soft" onClick={startChat}>Написать</button>
          </div>
        )}
      </div>

      <h2>Рецензии ({reviews.length})</h2>
      {reviews.map((r) => (
        <div key={r.id} className="card">
          <div className="stars">{'★'.repeat(r.rating)}</div>
          <div dangerouslySetInnerHTML={{ __html: r.body_html }} />
        </div>
      ))}
      {reviews.length === 0 && <p className="muted">Пока нет рецензий.</p>}
    </div>
  )
}
