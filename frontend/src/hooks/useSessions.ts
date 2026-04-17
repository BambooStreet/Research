import { useCallback, useEffect, useState } from 'react'
import { createSession, deleteSession, listSessions } from '../api/client'
import type { Session } from '../types'

export function useSessions() {
  const [sessions, setSessions] = useState<Session[]>([])
  const [activeSessionId, setActiveSessionId] = useState<string | null>(null)

  const refresh = useCallback(async () => {
    const list = await listSessions()
    setSessions(list)
  }, [])

  useEffect(() => {
    refresh()
  }, [refresh])

  const create = useCallback(async (title = '') => {
    const session = await createSession(title)
    setSessions((prev) => [session, ...prev])
    setActiveSessionId(session.id)
    return session
  }, [])

  const remove = useCallback(
    async (id: string) => {
      await deleteSession(id)
      setSessions((prev) => prev.filter((s) => s.id !== id))
      if (activeSessionId === id) {
        setActiveSessionId(null)
      }
    },
    [activeSessionId],
  )

  const updateSessionStage = useCallback((id: string, stage: Session['current_stage']) => {
    setSessions((prev) =>
      prev.map((s) => (s.id === id ? { ...s, current_stage: stage } : s)),
    )
  }, [])

  const activeSession = sessions.find((s) => s.id === activeSessionId) || null

  return {
    sessions,
    activeSession,
    activeSessionId,
    setActiveSessionId,
    create,
    remove,
    refresh,
    updateSessionStage,
  }
}
