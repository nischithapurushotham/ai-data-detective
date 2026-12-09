import { useEffect, useState } from 'react'
import {
  Bar,
  BarChart,
  CartesianGrid,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts'

type Answer = {
  id?: number
  question?: string
  ok: boolean
  clarify?: boolean
  sql: string
  summary?: string
  error?: string
  columns?: string[]
  rows?: (string | number | null)[][]
  truncated?: boolean
}

type HistoryItem = { id: number; question: string; created_at: string }
type Section = { heading: string; text?: string; items?: string[] }
type Group = { heading: string; questions: string[] }
type About = { title: string; sections: Section[]; question_groups: Group[] }

type SpeechEvent = {
  results: { [index: number]: { [index: number]: { transcript: string } } }
}
type Recognition = {
  lang: string
  interimResults: boolean
  onresult: ((event: SpeechEvent) => void) | null
  onerror: (() => void) | null
  onend: (() => void) | null
  start: () => void
}

const speechWindow = window as unknown as {
  SpeechRecognition?: new () => Recognition
  webkitSpeechRecognition?: new () => Recognition
}
const SpeechApi =
  speechWindow.SpeechRecognition ?? speechWindow.webkitSpeechRecognition

const cell = { padding: '6px 16px', borderBottom: '1px solid #8883' }

function chartData(answer: Answer) {
  const rows = answer.rows ?? []
  if (answer.columns?.length !== 2 || rows.length < 2 || rows.length > 20) {
    return null
  }
  const numeric = rows.every((r) => r[1] === null || typeof r[1] === 'number')
  if (!numeric) return null
  return rows.map((r) => ({ label: String(r[0] ?? 'No data'), value: r[1] }))
}

export default function App() {
  const [question, setQuestion] = useState('')
  const [answer, setAnswer] = useState<Answer | null>(null)
  const [about, setAbout] = useState<About | null>(null)
  const [history, setHistory] = useState<HistoryItem[]>([])
  const [showHistory, setShowHistory] = useState(false)
  const [message, setMessage] = useState('')
  const [loading, setLoading] = useState(false)
  const [listening, setListening] = useState(false)

  async function loadHistory() {
    try {
      const response = await fetch('/history')
      if (response.ok) setHistory(await response.json())
    } catch {
      setMessage('Could not load history.')
    }
  }

  async function loadAbout() {
    try {
      const response = await fetch('/about')
      if (!response.ok) throw new Error()
      setAbout(await response.json())
    } catch {
      setMessage('Could not load project information.')
    }
  }

  useEffect(() => {
    loadHistory()
    loadAbout()
  }, [])

  function listen() {
    if (!SpeechApi) {
      setMessage('Voice input is not supported in this browser. Try Chrome.')
      return
    }
    const recognition = new SpeechApi()
    recognition.lang = 'en-US'
    recognition.interimResults = false
    recognition.onresult = (event) => {
      setQuestion(event.results[0][0].transcript)
    }
    recognition.onerror = () => {
      setMessage('Could not hear you. Check microphone permission and try again.')
    }
    recognition.onend = () => setListening(false)
    setMessage('')
    setListening(true)
    recognition.start()
  }

  async function toggleAbout() {
    setMessage('')
    if (about) {
      setAbout(null)
      return
    }
    setAnswer(null)
    await loadAbout()
  }

  async function ask() {
    setLoading(true)
    setAnswer(null)
    setAbout(null)
    setMessage('')
    try {
      const response = await fetch('/ask', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question }),
      })
      if (!response.ok) throw new Error()
      const data = await response.json()
      if (data.kind === 'about') {
        setAbout(data)
      } else {
        setAnswer(data)
        await loadHistory()
      }
    } catch {
      setMessage('Request failed. Use 3-500 characters and check the server.')
    }
    setLoading(false)
  }

  async function openItem(id: number) {
    setMessage('')
    setAbout(null)
    try {
      const response = await fetch(`/history/${id}`)
      if (!response.ok) throw new Error()
      const item: Answer = await response.json()
      setQuestion(item.question ?? '')
      setAnswer(item)
    } catch {
      setMessage('Could not open that item.')
    }
  }

  function newQuestion() {
    setQuestion('')
    setAnswer(null)
    setAbout(null)
    setMessage('')
  }

  const data = answer?.ok ? chartData(answer) : null

  return (
    <div style={{ display: 'flex', minHeight: '100vh' }}>
      {showHistory && (
        <aside
          style={{
            width: 280,
            flexShrink: 0,
            position: 'sticky',
            top: 0,
            height: '100vh',
            overflowY: 'auto',
            boxSizing: 'border-box',
            padding: 12,
            textAlign: 'left',
            borderRight: '1px solid #8886',
          }}
        >
          <button onClick={newQuestion}>+ New question</button>
          <h3>History</h3>
          {history.length === 0 && <p>No questions yet.</p>}
          {history.map((item) => (
            <div key={item.id}>
              <button
                onClick={() => openItem(item.id)}
                style={{ width: '100%', textAlign: 'left', marginBottom: 6 }}
                title={new Date(item.created_at).toLocaleString()}
              >
                {item.question}
              </button>
            </div>
          ))}
        </aside>
      )}

      <div style={{ flex: 1, minWidth: 0 }}>
        <header
          style={{
            display: 'flex',
            justifyContent: 'space-between',
            padding: 16,
          }}
        >
          <button onClick={() => setShowHistory(!showHistory)}>
            {showHistory ? '✕ Close history' : '☰ History'}
          </button>
          <button onClick={toggleAbout}>
            {about ? 'Hide project info' : 'About this project'}
          </button>
        </header>

        <main
          style={{
            maxWidth: 800,
            margin: '0 auto',
            padding: '0 16px 48px',
            textAlign: 'center',
          }}
        >
          <h1>AI Data Detective</h1>

          <div style={{ display: 'flex', gap: 8, justifyContent: 'center' }}>
            <input
              value={question}
              onChange={(e) => setQuestion(e.target.value)}
              onKeyDown={(e) => {
                if (e.key === 'Enter' && !loading && question.trim().length >= 3) ask()
              }}
              placeholder="Ask about sales, or ask 'What is this project about?'"
              style={{ flex: 1, padding: 8 }}
            />
            <button onClick={listen} disabled={listening} title="Speak your question">
              {listening ? 'Listening...' : '🎤'}
            </button>
            <button onClick={ask} disabled={loading || question.trim().length < 3}>
              {loading ? 'Thinking...' : 'Ask'}
            </button>
          </div>

          <p>{message}</p>

          {about && (
            <section style={{ textAlign: 'left' }}>
              <h2>{about.title}</h2>
              {about.sections.map((section) => (
                <div key={section.heading}>
                  <h3>{section.heading}</h3>
                  {section.text && <p>{section.text}</p>}
                  {section.items && (
                    <ul>
                      {section.items.map((item) => <li key={item}>{item}</li>)}
                    </ul>
                  )}
                </div>
              ))}
              <h3>Questions you can ask</h3>
              <p>Click a question to put it in the search box, then press Ask.</p>
              {(about.question_groups ?? []).map((group) => (
                <details key={group.heading} style={{ marginBottom: 8 }}>
                  <summary>
                    <strong>{group.heading}</strong> ({group.questions.length})
                  </summary>
                  {group.questions.map((q) => (
                    <div key={q}>
                      <button
                        onClick={() => {
                          setQuestion(q)
                          window.scrollTo({ top: 0, behavior: 'smooth' })
                        }}
                        style={{ margin: '4px 0', textAlign: 'left' }}
                      >
                        {q}
                      </button>
                    </div>
                  ))}
                </details>
              ))}
            </section>
          )}

          {answer?.clarify && <p>I need a bit more detail: {answer.error}</p>}

          {answer && !answer.ok && !answer.clarify && (
            <p>Sorry, I couldn't answer that: {answer.error}</p>
          )}

          {answer?.ok && (
            <div>
              {answer.summary && (
                <p style={{ fontWeight: 600 }}>{answer.summary}</p>
              )}

              {data && (
                <div style={{ width: '100%', height: 300, marginBottom: 16 }}>
                  <ResponsiveContainer>
                    <BarChart data={data}>
                      <CartesianGrid strokeDasharray="3 3" opacity={0.3} />
                      <XAxis dataKey="label" interval={0} angle={-25} textAnchor="end" height={80} />
                      <YAxis />
                      <Tooltip />
                      <Bar dataKey="value" fill="#4f8ef7" />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              )}

              <div style={{ overflowX: 'auto' }}>
                <table style={{ margin: '0 auto', borderCollapse: 'collapse' }}>
                  <thead>
                    <tr>
                      {answer.columns?.map((c, i) => (
                        <th key={i} style={cell}>{c}</th>
                      ))}
                    </tr>
                  </thead>
                  <tbody>
                    {answer.rows?.map((row, i) => (
                      <tr key={i}>
                        {row.map((v, j) => (
                          <td key={j} style={cell}>{v ?? 'No data'}</td>
                        ))}
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              {answer.rows?.length === 0 && <p>No matching records.</p>}
              {answer.truncated && <p>Only the first rows are shown.</p>}
            </div>
          )}

          {answer?.sql && (
            <details style={{ marginTop: 16, textAlign: 'left' }}>
              <summary>Show how this was calculated</summary>
              <pre style={{ overflowX: 'auto' }}>{answer.sql}</pre>
            </details>
          )}
        </main>
      </div>
    </div>
  )
}