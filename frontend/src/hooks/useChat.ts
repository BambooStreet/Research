import { useCallback, useEffect, useState } from 'react'
import { getMessages, sendMessage } from '../api/client'
import type { Message, SSEEvent, Stage } from '../types'

export function useChat(sessionId: string | null) {
  const [messages, setMessages] = useState<Message[]>([])
  const [isStreaming, setIsStreaming] = useState(false)
  const [toolStatus, setToolStatus] = useState<string | null>(null)
  const [stageChanged, setStageChanged] = useState<Stage | null>(null)

  // Clear messages when session changes
  useEffect(() => {
    setMessages([])
    setStageChanged(null)
  }, [sessionId])

  const loadMessages = useCallback(async () => {
    if (!sessionId) {
      setMessages([])
      return
    }
    try {
      const msgs = await getMessages(sessionId)
      setMessages(msgs)
    } catch {
      // Session might not exist yet
    }
  }, [sessionId])

  const send = useCallback(
    async (content: string) => {
      if (!sessionId || isStreaming) return

      // Add user message optimistically
      const userMsg: Message = {
        id: Date.now(),
        role: 'user',
        content,
        stage: 'exploration',
        created_at: new Date().toISOString(),
      }
      setMessages((prev) => [...prev, userMsg])

      // Prepare streaming assistant message
      const assistantMsg: Message = {
        id: Date.now() + 1,
        role: 'assistant',
        content: '',
        stage: 'exploration',
        created_at: new Date().toISOString(),
      }
      setMessages((prev) => [...prev, assistantMsg])
      setIsStreaming(true)
      setToolStatus(null)
      setStageChanged(null)

      try {
        await sendMessage(sessionId, content, (event: SSEEvent) => {
          switch (event.type) {
            case 'text_delta':
              setMessages((prev) => {
                const updated = [...prev]
                const last = updated[updated.length - 1]
                if (last?.role === 'assistant') {
                  updated[updated.length - 1] = {
                    ...last,
                    content: last.content + (event.data as string),
                  }
                }
                return updated
              })
              break

            case 'tool_status': {
              const data = event.data as { tool: string; status: string }
              setToolStatus(`${data.tool}: ${data.status}`)
              break
            }

            case 'tool_result':
              setToolStatus(null)
              break

            case 'stage_change': {
              const data = event.data as { to: Stage }
              setStageChanged(data.to)
              break
            }

            case 'error': {
              const errorText = event.data as string
              setMessages((prev) => {
                const updated = [...prev]
                const last = updated[updated.length - 1]
                if (last?.role === 'assistant') {
                  updated[updated.length - 1] = {
                    ...last,
                    content: last.content + `\n\n**Error:** ${errorText}`,
                  }
                }
                return updated
              })
              break
            }

            case 'done':
              setToolStatus(null)
              break
          }
        })
      } catch (err) {
        setMessages((prev) => {
          const updated = [...prev]
          const last = updated[updated.length - 1]
          if (last?.role === 'assistant') {
            updated[updated.length - 1] = {
              ...last,
              content: `Connection error: ${err instanceof Error ? err.message : 'Unknown error'}`,
            }
          }
          return updated
        })
      } finally {
        setIsStreaming(false)
        setToolStatus(null)
      }
    },
    [sessionId, isStreaming],
  )

  return {
    messages,
    isStreaming,
    toolStatus,
    stageChanged,
    send,
    loadMessages,
  }
}
