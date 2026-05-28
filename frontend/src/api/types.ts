export interface User {
  id: number
  username: string
  email?: string
  avatar: string | null
  bio: string
  reading_goal: number
  is_private: boolean
  is_verified: boolean
  date_joined?: string
  followers_count: number
  following_count: number
  is_following: boolean
}

export interface PublicUser {
  id: number
  username: string
  avatar: string | null
  is_verified: boolean
}

export interface Author { id: number; name: string; slug: string; bio: string; photo: string | null }
export interface Genre { id: number; name: string; slug: string }

export interface Book {
  id: number
  title: string
  slug: string
  authors: Author[]
  genres: Genre[]
  cover: string | null
  year: number | null
  language: string
  avg_rating: number
  ratings_count: number
  status: string
  formats: string[]
  description?: string
  files?: { id: number; format: string; file: string; size: number }[]
  owner?: PublicUser
  visibility?: string
}

export interface BookContent {
  format: string
  title: string
  html?: string
  file_url?: string
}

export interface Section { id: number; title: string; slug: string; description: string; threads_count: number }
export interface Thread {
  id: number; section: number; title: string; slug: string; author: PublicUser
  book: number | null; book_title?: string; is_pinned: boolean; is_locked: boolean
  views_count: number; posts_count: number; created_at: string
}
export interface Post {
  id: number; thread: number; parent: number | null; author: PublicUser
  body_md: string; body_html: string; is_spoiler: boolean; score: number
  my_vote: number; created_at: string; edited_at: string | null
}

export interface Review {
  id: number; user: PublicUser; book: number; rating: number
  body_md: string; body_html: string; created_at: string
}
export interface Shelf {
  id: number; name: string; kind: string; items_count: number
  items: { id: number; book: number; book_title: string; cover: string | null; slug: string; added_at: string }[]
}
export interface ActivityEvent {
  id: number; actor: PublicUser; verb: string; verb_display: string
  book: number | null; book_title?: string; book_slug?: string; created_at: string
}
export interface Quote {
  id: number; user: PublicUser; book: number; book_title: string
  text: string; position: string; is_public: boolean; likes_count: number; created_at: string
}

export interface Message {
  id: number; conversation: number; sender: PublicUser; body: string
  attachment: string | null; reply_to: number | null; edited_at: string | null
  is_deleted: boolean; created_at: string
}
export interface Conversation {
  id: number; kind: string; title: string; display_title: string
  members: PublicUser[]; last_message: Message | null; unread_count: number; updated_at: string
}

export interface Notification {
  id: number; actor: string | null; verb: string; verb_display: string
  text: string; url: string; is_read: boolean; created_at: string
}

export interface Paginated<T> { count: number; next: string | null; previous: string | null; results: T[] }
