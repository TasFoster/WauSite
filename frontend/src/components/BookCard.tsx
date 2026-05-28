import { Link } from 'react-router-dom'
import type { Book } from '../api/types'

export function Stars({ value }: { value: number }) {
  const full = Math.round(value)
  return <span className="stars">{'★'.repeat(full)}{'☆'.repeat(5 - full)}</span>
}

export default function BookCard({ book }: { book: Book }) {
  return (
    <Link to={`/books/${book.slug}`} className="col" style={{ gap: '0.4rem' }}>
      <div className="book-cover">
        {book.cover ? <img src={book.cover} alt={book.title} /> : <span>{book.title}</span>}
      </div>
      <strong style={{ fontSize: '0.95rem', lineHeight: 1.2 }}>{book.title}</strong>
      <span className="muted">{book.authors.map((a) => a.name).join(', ')}</span>
      {book.ratings_count > 0 && (
        <span className="muted"><Stars value={book.avg_rating} /> {book.avg_rating}</span>
      )}
    </Link>
  )
}
