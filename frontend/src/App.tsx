import { useCallback, useEffect, useRef, useState } from 'react'
import { getArtifacts, getEvidence } from './api/client'
import { ChatView } from './components/ChatView'
import { EvidencePanel } from './components/EvidencePanel'
import { SelectedIdeaPanel } from './components/SelectedIdeaPanel'
import { SessionSidebar } from './components/SessionSidebar'
import { StageIndicator } from './components/StageIndicator'
import { useChat } from './hooks/useChat'
import { useSessions } from './hooks/useSessions'
import type { Artifact, EvidenceItem } from './types'

function App() {
  const {
    sessions,
    activeSession,
    activeSessionId,
    setActiveSessionId,
    create,
    remove,
    updateSessionStage,
  } = useSessions()

  const { messages, isStreaming, toolStatus, stageChanged, send, loadMessages } =
    useChat(activeSessionId)

  const [artifacts, setArtifacts] = useState<Artifact[]>([])
  const [evidence, setEvidence] = useState<EvidenceItem[]>([])
  const [rightPanel, setRightPanel] = useState<'idea' | 'evidence'>('idea')

  // Pending message to send after session creation
  const pendingMessageRef = useRef<string | null>(null)

  // Load messages when session changes
  useEffect(() => {
    loadMessages()
    if (activeSessionId) {
      getArtifacts(activeSessionId).then(setArtifacts)
      getEvidence(activeSessionId).then(setEvidence)
    } else {
      setArtifacts([])
      setEvidence([])
    }
  }, [activeSessionId, loadMessages])

  // Send pending message after session is ready
  useEffect(() => {
    if (activeSessionId && pendingMessageRef.current) {
      const msg = pendingMessageRef.current
      pendingMessageRef.current = null
      send(msg)
    }
  }, [activeSessionId, send])

  // Handle stage changes from streaming
  useEffect(() => {
    if (stageChanged && activeSessionId) {
      updateSessionStage(activeSessionId, stageChanged)
    }
  }, [stageChanged, activeSessionId, updateSessionStage])

  // Refresh artifacts after streaming completes
  useEffect(() => {
    if (!isStreaming && activeSessionId) {
      getArtifacts(activeSessionId).then(setArtifacts)
      getEvidence(activeSessionId).then(setEvidence)
    }
  }, [isStreaming, activeSessionId])

  const handleSend = useCallback(
    async (message: string) => {
      if (!activeSessionId) {
        pendingMessageRef.current = message
        await create()
        return
      }
      send(message)
    },
    [activeSessionId, create, send],
  )

  const currentStage = activeSession?.current_stage || 'exploration'

  return (
    <div className="flex h-screen bg-zinc-950 text-zinc-100">
      <SessionSidebar
        sessions={sessions}
        activeSessionId={activeSessionId}
        onSelect={setActiveSessionId}
        onCreate={() => create()}
        onDelete={remove}
      />

      <div className="flex-1 flex flex-col min-w-0">
        <StageIndicator currentStage={currentStage} />
        <div className="flex-1 flex min-h-0">
          <div className="flex-1 flex flex-col min-w-0">
            <ChatView
              messages={messages}
              isStreaming={isStreaming}
              toolStatus={toolStatus}
              onSend={handleSend}
            />
          </div>

          <div className="w-80 border-l border-zinc-700 flex flex-col bg-zinc-900">
            <div className="flex border-b border-zinc-700">
              <button
                onClick={() => setRightPanel('idea')}
                className={`flex-1 px-3 py-2 text-xs font-medium ${
                  rightPanel === 'idea'
                    ? 'text-blue-400 border-b-2 border-blue-400'
                    : 'text-zinc-500 hover:text-zinc-300'
                }`}
              >
                Idea
              </button>
              <button
                onClick={() => setRightPanel('evidence')}
                className={`flex-1 px-3 py-2 text-xs font-medium ${
                  rightPanel === 'evidence'
                    ? 'text-blue-400 border-b-2 border-blue-400'
                    : 'text-zinc-500 hover:text-zinc-300'
                }`}
              >
                Evidence
              </button>
            </div>
            <div className="flex-1 overflow-y-auto">
              {rightPanel === 'idea' ? (
                <SelectedIdeaPanel artifacts={artifacts} currentStage={currentStage} />
              ) : (
                <EvidencePanel evidence={evidence} />
              )}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

export default App
