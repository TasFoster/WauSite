import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { AxiosError } from 'axios'

export default function RegisterPage() {
  const { register } = useAuth()
  const navigate = useNavigate()
  const [email, setEmail] = useState('')
  const [username, setUsername] = useState('')
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')

  const submit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')
    try {
      await register(email, username, password)
      navigate('/')
    } catch (err) {
      const ax = err as AxiosError<Record<string, string[]>>
      const data = ax.response?.data
      setError(data ? Object.values(data).flat().join(' ') : 'Ошибка регистрации.')
    }
  }

  return (
    <div className="card" style={{ maxWidth: 380, margin: '2rem auto' }}>
      <h2>Регистрация</h2>
      <form onSubmit={submit}>
        <label>Email</label>
        <input type="email" value={email} onChange={(e) => setEmail(e.target.value)} required />
        <label>Имя пользователя</label>
        <input value={username} onChange={(e) => setUsername(e.target.value)} required />
        <label>Пароль (мин. 8 символов)</label>
        <input type="password" value={password} onChange={(e) => setPassword(e.target.value)} required minLength={8} />
        {error && <p className="error">{error}</p>}
        <button style={{ marginTop: '1rem', width: '100%' }}>Создать аккаунт</button>
      </form>
      <p className="muted" style={{ marginTop: '1rem' }}>
        Уже есть аккаунт? <Link to="/login">Войти</Link>
      </p>
    </div>
  )
}
