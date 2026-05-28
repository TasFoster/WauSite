import { useEffect, useRef, useState, useCallback } from 'react'
import { Link, useParams } from 'react-router-dom'
import ePub from 'epubjs'
import * as pdfjsLib from 'pdfjs-dist'
import workerUrl from 'pdfjs-dist/build/pdf.worker.min.mjs?url'
import api from '../api/client'
import type { Book, BookContent } from '../api/types'

pdfjsLib.GlobalWorkerOptions.workerSrc = workerUrl

type Theme = 'day' | 'sepia' | 'night'

export default function ReaderPage() {
  const { slug } = useParams()
  const [content, setContent] = useState<BookContent | null>(null)
  const [book, setBook] = useState<Book | null>(null)
  const [theme, setTheme] = useState<Theme>('sepia')
  const [fontSize, setFontSize] = useState(18)
  const [error, setError] = useState('')
  const viewerRef = useRef<HTMLDivElement>(null)
  const renditionRef = useRef<ReturnType<typeof ePub>['rendition'] | null>(null)

  useEffect(() => {
    api.get<Book>(`/library/books/${slug}/`).then(({ data }) => setBook(data))
    api.get<BookContent>(`/reader/books/${slug}/content/`)
      .then(({ data }) => setContent(data))
      .catch(() => setError('Не удалось загрузить книгу (нет доступа или файла).'))
  }, [slug])

  const saveProgress = useCallback((position: string, percent: number) => {
    if (!book) return
    api.post('/reader/progress/', { book: book.id, position, percent })
  }, [book])

  // --- EPUB ---
  useEffect(() => {
    if (content?.format !== 'epub' || !content.file_url || !viewerRef.current) return
    const epubBook = ePub(content.file_url)
    const rendition = epubBook.renderTo(viewerRef.current, {
      width: '100%', height: '100%', flow: 'paginated',
    })
    renditionRef.current = rendition
    rendition.display()
    rendition.on('relocated', (loc: { start: { cfi: string; percentage: number } }) => {
      saveProgress(loc.start.cfi, Math.round(loc.start.percentage * 100))
    })
    return () => { epubBook.destroy() }
  }, [content, saveProgress])

  // --- PDF ---
  const [pdfDoc, setPdfDoc] = useState<pdfjsLib.PDFDocumentProxy | null>(null)
  const [pdfPage, setPdfPage] = useState(1)
  const canvasRef = useRef<HTMLCanvasElement>(null)
  useEffect(() => {
    if (content?.format !== 'pdf' || !content.file_url) return
    pdfjsLib.getDocument(content.file_url).promise.then(setPdfDoc).catch(() => setError('Ошибка PDF.'))
  }, [content])
  useEffect(() => {
    if (!pdfDoc || !canvasRef.current) return
    pdfDoc.getPage(pdfPage).then((page) => {
      const viewport = page.getViewport({ scale: 1.4 })
      const canvas = canvasRef.current!
      const ctx = canvas.getContext('2d')!
      canvas.width = viewport.width
      canvas.height = viewport.height
      page.render({ canvas, canvasContext: ctx, viewport })
      saveProgress(String(pdfPage), Math.round((pdfPage / pdfDoc.numPages) * 100))
    })
  }, [pdfDoc, pdfPage, saveProgress])

  // --- HTML (fb2/txt) scroll progress ---
  const htmlRef = useRef<HTMLDivElement>(null)
  const onHtmlScroll = () => {
    const el = htmlRef.current
    if (!el) return
    const pct = Math.round((el.scrollTop / (el.scrollHeight - el.clientHeight || 1)) * 100)
    saveProgress(String(el.scrollTop), pct)
  }

  if (error) return <div className="reader-shell"><p className="error">{error}</p><Link to="/">← Назад</Link></div>
  if (!content) return <div className="spinner">Загрузка книги…</div>

  const isHtml = content.format === 'fb2' || content.format === 'txt'

  return (
    <div className={`theme-${theme}`} style={{ minHeight: '100vh' }}>
      <div className="row between center" style={{ padding: '0.6rem 1rem', borderBottom: '1px solid var(--border)', position: 'sticky', top: 0, background: 'inherit', zIndex: 10 }}>
        <Link to={book ? `/books/${book.slug}` : '/'}>← {content.title}</Link>
        <div className="row center">
          <button className="btn-sm btn-soft" onClick={() => setFontSize((f) => Math.max(12, f - 2))}>A−</button>
          <button className="btn-sm btn-soft" onClick={() => setFontSize((f) => Math.min(32, f + 2))}>A+</button>
          {(['day', 'sepia', 'night'] as Theme[]).map((t) => (
            <button key={t} className="btn-sm btn-soft" onClick={() => setTheme(t)}
              style={{ fontWeight: theme === t ? 700 : 400 }}>
              {t === 'day' ? 'День' : t === 'sepia' ? 'Сепия' : 'Ночь'}
            </button>
          ))}
        </div>
      </div>

      {isHtml && (
        <div ref={htmlRef} onScroll={onHtmlScroll} style={{ height: 'calc(100vh - 56px)', overflowY: 'auto' }}>
          <div className="reader-shell reader-content" style={{ fontSize }}
            dangerouslySetInnerHTML={{ __html: content.html || '' }} />
        </div>
      )}

      {content.format === 'epub' && (
        <div style={{ height: 'calc(100vh - 56px)' }}>
          <div ref={viewerRef} style={{ height: '100%' }} />
          <div className="row between" style={{ padding: '0 1rem' }}>
            <button className="btn-soft" onClick={() => renditionRef.current?.prev()}>← Назад</button>
            <button className="btn-soft" onClick={() => renditionRef.current?.next()}>Вперёд →</button>
          </div>
        </div>
      )}

      {content.format === 'pdf' && (
        <div className="reader-shell col center">
          <canvas ref={canvasRef} style={{ maxWidth: '100%', boxShadow: 'var(--shadow)' }} />
          <div className="row center">
            <button className="btn-soft" disabled={pdfPage <= 1} onClick={() => setPdfPage((p) => p - 1)}>←</button>
            <span className="muted">{pdfPage} / {pdfDoc?.numPages ?? '…'}</span>
            <button className="btn-soft" disabled={!!pdfDoc && pdfPage >= pdfDoc.numPages} onClick={() => setPdfPage((p) => p + 1)}>→</button>
          </div>
        </div>
      )}
    </div>
  )
}
