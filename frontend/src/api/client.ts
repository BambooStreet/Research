import type { Artifact, EvidenceItem, Message, Session, SSEEvent } from '../types'

const API = '/api'

// --- Sessions ---

export async function createSession(title = ''): Promise<Session> {
  const res = await fetch(`${API}/sessions`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ title }),
  })
  return res.json()
}

export async function listSessions(): Promise<Session[]> {
  const res = await fetch(`${API}/sessions`)
  const data = await res.json()
  return data.sessions
}

export async function deleteSession(id: string): Promise<void> {
  await fetch(`${API}/sessions/${id}`, { method: 'DELETE' })
}

export async function getMessages(sessionId: string): Promise<Message[]> {
  const res = await fetch(`${API}/sessions/${sessionId}/messages`)
  return res.json()
}

export async function getArtifacts(sessionId: string): Promise<Artifact[]> {
  const res = await fetch(`${API}/sessions/${sessionId}/artifacts`)
  return res.json()
}

export async function getEvidence(sessionId: string): Promise<EvidenceItem[]> {
  const res = await fetch(`${API}/sessions/${sessionId}/evidence`)
  return res.json()
}

// --- Chat (SSE) ---

export async function sendMessage(
  sessionId: string,
  message: string,
  onEvent: (event: SSEEvent) => void,
): Promise<void> {
  const res = await fetch(`${API}/chat`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ session_id: sessionId, message }),
  })

  if (!res.body) throw new Error('No response body')

  const reader = res.body.getReader()
  const decoder = new TextDecoder()
  let buffer = ''

  while (true) {
    const { done, value } = await reader.read()
    if (done) break

    buffer += decoder.decode(value, { stream: true })
    const lines = buffer.split('\n')
    buffer = lines.pop() || ''

    for (const line of lines) {
      if (line.startsWith('data: ')) {
        try {
          const event: SSEEvent = JSON.parse(line.slice(6))
          onEvent(event)
        } catch {
          // skip malformed events
        }
      }
    }
  }
}

// --- Upload ---

export async function uploadPaper(file: File): Promise<{ paper_id: number; title: string }> {
  const formData = new FormData()
  formData.append('file', file)
  const res = await fetch(`${API}/upload/paper`, {
    method: 'POST',
    body: formData,
  })
  if (!res.ok) {
    const err = await res.json()
    throw new Error(err.detail || 'Upload failed')
  }
  return res.json()
}
