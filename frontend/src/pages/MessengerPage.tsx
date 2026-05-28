import { useEffect, useRef, useState } from 'react'
import api, { tokens } from '../api/client'
import type { Conversation, Message, Paginated } from '../api/types'
import { useAuth } from '../context/AuthContext'

export default function MessengerPage() {
  const { user } = useAuth()
  const [conversations, setConversations] = useState<Conversation[]>([])
  const [active, setActive] = useState<Conversation | null>(null)
  const [messages, setMessages] = useState<Message[]>([])
  const [draft, setDraft] = useState('')
  const [typing, setTyping] = useState('')
  const wsRef = useRef<WebSocket | null>(null)
  const bottomRef = useRef<HTMLDivElement>(null)
  const typingTimer = useRef<number | undefined>(undefined)

  useEffect(() => {
    api.get<Paginated<Conversation>>('/messenger/conversations/').then(({ data }) => setConversations(data.results))
  }, [])

  useEffect(() => { bottomRef.current?.scrollIntoView({ behavior: 'smooth' }) }, [messages])

  const openConversation = async (convo: Conversation) => {
    setActive(convo)
    setMessages([])
    const { data } = await api.get<Paginated<Message>>(`/messenger/messages/?conversation=${convo.id}`)
    setMessages(data.results)
    api.post(`/messenger/conversations/${convo.id}/mark_read/`)

    wsRef.current?.close()
    const proto = location.protocol === 'https:' ? 'wss' : 'ws'
    const ws = new WebSocket(`${proto}://${location.host}/ws/chat/${convo.id}/?token=${tokens.access}`)
    ws.onmessage = (ev) => {
      const data = JSON.parse(ev.data)
      if (data.type === 'message') setMessages((m) => [...m, data.message])
      else if (data.type === 'typing') {
        setTyping(`${data.user} печатает…`)
        clearTimeout(typingTimer.current)
        typingTimer.current = window.setTimeout(() => setTyping(''), 2000)
      }
    }
    wsRef.current = ws
  }

  useEffect(() => () => wsRef.current?.close(), [])

  const send = (e: React.FormEvent) => {
    e.preventDefault()
    if (!draft.trim() || !wsRef.current) return
    wsRef.current.send(JSON.stringify({ type: 'message', body: draft }))
    setDraft('')
  }

  const onType = () => wsRef.current?.send(JSON.stringify({ type: 'typing' }))

  return (
    <div className="col">
      <h1>Сообщения</h1>
      <div className="chat-layout card">
        <div className="chat-list col" style={{ gap: '0.2rem' }}>
          {conversations.map((c) => (
            <div key={c.id} className={`convo-item ${active?.id === c.id ? 'active' : ''}`}
              onClick={() => openConversation(c)}>
              <strong>{c.display_title}</strong>
              {c.unread_count > 0 && <span className="badge">{c.unread_count}</span>}
              <div className="muted" style={{ fontSize: '0.8rem', whiteSpace: 'nowrap', overflow: 'hidden', textOverflow: 'ellipsis' }}>
                {c.last_message?.body || 'Нет сообщений'}
              </div>
            </div>
          ))}
          {conversations.length === 0 && <p className="muted">Нет диалогов. Начните с профиля пользователя.</p>}
        </div>

        <div className="chat-thread card" style={{ padding: 0 }}>
          {active ? (
            <>
              <div className="messages">
                {messages.filter((m) => !m.is_deleted).map((m) => (
                  <div key={m.id} className={`msg ${m.sender.id === user?.id ? 'mine' : ''}`}>
                    {m.sender.id !== user?.id && <div className="muted" style={{ fontSize: '0.75rem' }}>{m.sender.username}</div>}
                    {m.body}
                  </div>
                ))}
                <div ref={bottomRef} />
              </div>
              {typing && <div className="muted" style={{ padding: '0 1rem' }}>{typing}</div>}
              <form onSubmit={send} className="row" style={{ padding: '0.6rem', borderTop: '1px solid var(--border)' }}>
                <input placeholder="Сообщение…" value={draft}
                  onChange={(e) => { setDraft(e.target.value); onType() }} />
                <button>➤</button>
              </form>
            </>
          ) : (
            <div className="spinner">Выберите диалог</div>
          )}
        </div>
      </div>
    </div>
  )
}
